import uuid
from datetime import date, datetime
from typing import Any
from django.db import transaction
from django.db.models import Q, QuerySet
from django.utils import timezone

from contas.models import PerfilCooperativa, Usuario
from coletas.exceptions import (
    AcessoNegado,
    ComprovanteNaoEncontrado,
    DadosInvalidos,
    JustificativaObrigatoria,
    RotaNaoEncontrada,
    SolicitacaoInvalidaParaRota,
    SolicitacaoNaoDisponivel,
)
from coletas.models import (
    AtendimentoSolicitacao,
    ComprovanteColeta,
    ConfirmacaoColeta,
    ItemRota,
    RotaColeta,
    StatusRota,
)
from solicitacoes.models import (
    Equipamento,
    SolicitacaoDescarte,
    StatusEquipamento,
    StatusSolicitacao,
)


class ColetaService:
    @classmethod
    def listar_solicitacoes_abertas(
        cls,
        cooperativa: PerfilCooperativa,
    ) -> QuerySet[SolicitacaoDescarte]:
        return (
            SolicitacaoDescarte.objects.filter(
                status=StatusSolicitacao.AGENDADA,
            )
            .filter(
                Q(cooperativa_escolhida__isnull=True) | Q(cooperativa_escolhida=cooperativa)
            )
            .select_related("endereco_coleta", "cooperativa_escolhida")
            .prefetch_related("equipamentos")
        )

    @classmethod
    def aceitar_solicitacao(
        cls,
        solicitacao_id: int,
        cooperativa: PerfilCooperativa,
    ) -> SolicitacaoDescarte:
        with transaction.atomic():
            try:
                solicitacao = SolicitacaoDescarte.objects.select_for_update().get(pk=solicitacao_id)
            except SolicitacaoDescarte.DoesNotExist as exc:
                raise SolicitacaoNaoDisponivel("Solicitação não encontrada.") from exc

            if solicitacao.status != StatusSolicitacao.AGENDADA:
                raise SolicitacaoNaoDisponivel("Esta solicitação já foi aceita ou não está mais disponível.")

            if (
                solicitacao.cooperativa_escolhida
                and solicitacao.cooperativa_escolhida_id != cooperativa.id
            ):
                raise AcessoNegado("Esta solicitação foi direcionada a outra cooperativa.")

            AtendimentoSolicitacao.objects.create(
                solicitacao=solicitacao,
                cooperativa=cooperativa,
            )

            solicitacao.status = StatusSolicitacao.ACEITA
            solicitacao.save(update_fields=["status", "updated_at"])

        return solicitacao

    @classmethod
    def recusar_solicitacao_direcionada(
        cls,
        solicitacao_id: int,
        cooperativa: PerfilCooperativa,
    ) -> SolicitacaoDescarte:
        with transaction.atomic():
            try:
                solicitacao = SolicitacaoDescarte.objects.select_for_update().get(pk=solicitacao_id)
            except SolicitacaoDescarte.DoesNotExist as exc:
                raise SolicitacaoNaoDisponivel("Solicitação não encontrada.") from exc

            if solicitacao.cooperativa_escolhida_id != cooperativa.id:
                raise AcessoNegado("Você não pode recusar uma solicitação que não foi direcionada a você.")

            solicitacao.cooperativa_escolhida = None
            solicitacao.save(update_fields=["cooperativa_escolhida", "updated_at"])

        return solicitacao

    @classmethod
    def montar_rota(
        cls,
        cooperativa: PerfilCooperativa,
        data_rota: date,
        coletor: str,
        solicitacao_ids_ordenados: list[int],
    ) -> RotaColeta:
        if not solicitacao_ids_ordenados:
            raise DadosInvalidos("A rota precisa ter pelo menos uma solicitação de parada.")

        with transaction.atomic():
            solicitacoes = list(
                SolicitacaoDescarte.objects.filter(
                    pk__in=solicitacao_ids_ordenados,
                    atendimento__cooperativa=cooperativa,
                    data_agendamento=data_rota,
                ).prefetch_related("equipamentos")
            )

            if len(solicitacoes) != len(set(solicitacao_ids_ordenados)):
                raise SolicitacaoInvalidaParaRota(
                    "Algumas solicitações não foram aceitas por sua cooperativa ou não estão agendadas para esta data."
                )

            solicitacoes_dict = {s.id: s for s in solicitacoes}

            alerta_perigo = any(
                eq.exige_cuidado_especial
                for s in solicitacoes
                for eq in s.equipamentos.all()
            )

            rota = RotaColeta.objects.create(
                cooperativa=cooperativa,
                data_rota=data_rota,
                coletor_responsavel=coletor.strip(),
                alerta_itens_perigosos=alerta_perigo,
                status=StatusRota.EM_ANDAMENTO,
            )

            for idx, sol_id in enumerate(solicitacao_ids_ordenados, start=1):
                ItemRota.objects.create(
                    rota=rota,
                    solicitacao=solicitacoes_dict[sol_id],
                    ordem=idx,
                )

        return rota

    @classmethod
    def reordenar_paradas(
        cls,
        rota_id: int,
        cooperativa: PerfilCooperativa,
        nova_ordem_ids: list[int],
    ) -> None:
        with transaction.atomic():
            try:
                rota = RotaColeta.objects.get(pk=rota_id, cooperativa=cooperativa)
            except RotaColeta.DoesNotExist as exc:
                raise RotaNaoEncontrada("Rota não encontrada.") from exc

            itens = {item.solicitacao_id: item for item in rota.paradas.all()}
            if set(itens.keys()) != set(nova_ordem_ids):
                raise DadosInvalidos("A nova ordem deve conter exatamente as paradas da rota.")

            for nova_pos, sol_id in enumerate(nova_ordem_ids, start=1):
                item = itens[sol_id]
                # Para evitar conflito temporário de constraint, usamos offset se necessário
                item.ordem = nova_pos + 10000
                item.save(update_fields=["ordem"])

            for nova_pos, sol_id in enumerate(nova_ordem_ids, start=1):
                item = itens[sol_id]
                item.ordem = nova_pos
                item.save(update_fields=["ordem"])

    @classmethod
    def confirmar_coleta(
        cls,
        solicitacao_id: int,
        cooperativa: PerfilCooperativa,
        coletor: str,
        equipamentos_recolhidos_ids: list[int],
        data_hora: datetime,
        observacoes: str = "",
    ) -> ComprovanteColeta:
        with transaction.atomic():
            try:
                solicitacao = (
                    SolicitacaoDescarte.objects.select_for_update(of=("self",))
                    .prefetch_related("equipamentos")
                    .select_related("doador", "atendimento__cooperativa")
                    .get(pk=solicitacao_id)
                )
            except SolicitacaoDescarte.DoesNotExist as exc:
                raise SolicitacaoNaoDisponivel("Solicitação não encontrada.") from exc

            if not hasattr(solicitacao, "atendimento") or solicitacao.atendimento.cooperativa_id != cooperativa.id:
                raise AcessoNegado("Sua cooperativa não é a responsável pelo atendimento desta solicitação.")

            if solicitacao.status != StatusSolicitacao.ACEITA:
                raise SolicitacaoNaoDisponivel("Apenas solicitações aceitas podem ter a coleta confirmada.")

            todos_equipamentos = list(solicitacao.equipamentos.all())
            recolhidos_ids_set = set(equipamentos_recolhidos_ids)

            itens_recolhidos = []
            itens_nao_recolhidos = []

            for eq in todos_equipamentos:
                if eq.id in recolhidos_ids_set:
                    eq.status = StatusEquipamento.RECOLHIDO
                    itens_recolhidos.append(eq)
                else:
                    eq.status = StatusEquipamento.NAO_RECOLHIDO
                    itens_nao_recolhidos.append(eq)
                eq.save(update_fields=["status"])

            if itens_nao_recolhidos and not observacoes.strip():
                raise JustificativaObrigatoria(
                    "Existem equipamentos não recolhidos. É obrigatório informar o motivo nas observações."
                )

            solicitacao.status = StatusSolicitacao.COLETADA
            solicitacao.save(update_fields=["status", "updated_at"])

            confirmacao = ConfirmacaoColeta.objects.create(
                solicitacao=solicitacao,
                cooperativa=cooperativa,
                data_hora_coleta=data_hora,
                coletor_responsavel=coletor.strip(),
                observacoes=observacoes.strip(),
            )

            num_comprovante = f"COMP-{solicitacao.id}-{uuid.uuid4().hex[:8].upper()}"

            dados_congelados = {
                "numero_comprovante": num_comprovante,
                "solicitacao_id": solicitacao.id,
                "doador_nome": solicitacao.doador.first_name or solicitacao.doador.username,
                "doador_tipo": solicitacao.doador.get_tipo_display(),
                "cooperativa_nome": cooperativa.razao_social,
                "cooperativa_cnpj": cooperativa.cnpj,
                "data_hora_coleta": data_hora.strftime("%d/%m/%Y %H:%M"),
                "coletor_responsavel": coletor.strip(),
                "equipamentos_recolhidos": [
                    {
                        "id": eq.id,
                        "tipo": eq.get_tipo_display(),
                        "marca": eq.marca,
                        "modelo": eq.modelo,
                        "peso_estimado": float(eq.peso_estimado) if eq.peso_estimado else None,
                    }
                    for eq in itens_recolhidos
                ],
                "equipamentos_nao_recolhidos": [
                    {"id": eq.id, "tipo": eq.get_tipo_display()}
                    for eq in itens_nao_recolhidos
                ],
                "observacoes": observacoes.strip(),
            }

            comprovante = ComprovanteColeta.objects.create(
                confirmacao=confirmacao,
                numero_comprovante=num_comprovante,
                dados_congelados=dados_congelados,
            )

        return comprovante

    @classmethod
    def obter_comprovante(cls, numero_comprovante: str, usuario: Usuario) -> ComprovanteColeta:
        try:
            comprovante = ComprovanteColeta.objects.select_related(
                "confirmacao__solicitacao__doador",
                "confirmacao__cooperativa__usuario",
            ).get(numero_comprovante=numero_comprovante)
        except ComprovanteColeta.DoesNotExist as exc:
            raise ComprovanteNaoEncontrado("Comprovante não encontrado.") from exc

        solicitacao = comprovante.confirmacao.solicitacao
        eh_doador = (solicitacao.doador_id == usuario.id)
        eh_cooperativa = (comprovante.confirmacao.cooperativa.usuario_id == usuario.id)

        if not (eh_doador or eh_cooperativa or usuario.is_superuser):
            raise AcessoNegado("Você não tem permissão para visualizar este comprovante.")

        return comprovante
