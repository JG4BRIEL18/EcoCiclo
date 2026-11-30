from datetime import date
from decimal import Decimal
from typing import Any
from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone

from contas.models import Endereco, PerfilCooperativa, Usuario
from solicitacoes.exceptions import (
    CooperativaIncompativel,
    DadosInvalidos,
    DataInvalida,
    EquipamentoNaoEncontrado,
    OperacaoNaoPermitida,
    SolicitacaoBloqueada,
    SolicitacaoNaoEncontrada,
    SolicitacaoSemEquipamentos,
)
from solicitacoes.models import (
    Equipamento,
    PeriodoColeta,
    SolicitacaoDescarte,
    StatusEquipamento,
    StatusSolicitacao,
    TipoEquipamento,
)


class SolicitacaoService:
    @classmethod
    def _obter_endereco_padrao_doador(cls, doador: Usuario) -> Endereco:
        if hasattr(doador, "perfil_doador_pf"):
            return doador.perfil_doador_pf.endereco
        elif hasattr(doador, "perfil_doador_pj"):
            return doador.perfil_doador_pj.endereco
        raise DadosInvalidos("O doador não possui endereço cadastrado no perfil.")

    @classmethod
    def criar_rascunho(cls, doador: Usuario, endereco_id: int | None = None) -> SolicitacaoDescarte:
        if endereco_id:
            try:
                endereco = Endereco.objects.get(pk=endereco_id)
            except Endereco.DoesNotExist as exc:
                raise DadosInvalidos("Endereço informado não existe.") from exc
        else:
            endereco = cls._obter_endereco_padrao_doador(doador)

        return SolicitacaoDescarte.objects.create(
            doador=doador,
            endereco_coleta=endereco,
            status=StatusSolicitacao.RASCUNHO,
        )

    @classmethod
    def adicionar_equipamento(
        cls,
        solicitacao_id: int,
        doador: Usuario,
        dados: dict[str, Any],
    ) -> Equipamento:
        try:
            solicitacao = SolicitacaoDescarte.objects.get(pk=solicitacao_id, doador=doador)
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status != StatusSolicitacao.RASCUNHO:
            raise SolicitacaoBloqueada("Novos equipamentos só podem ser adicionados em rascunhos.")

        tipo = dados.get("tipo")
        if not tipo or tipo not in TipoEquipamento.values:
            raise DadosInvalidos("Tipo de equipamento inválido ou não informado.")

        peso = dados.get("peso_estimado")
        tempo_uso = dados.get("tempo_uso_anos")

        if (peso is None or peso == "") and (tempo_uso is None or tempo_uso == ""):
            raise DadosInvalidos("É obrigatório informar a estimativa de peso ou o tempo de uso.")

        peso_val = Decimal(str(peso)) if peso not in (None, "") else None
        tempo_val = int(tempo_uso) if tempo_uso not in (None, "") else None

        exige_cuidado = (tipo == TipoEquipamento.BATERIA) or bool(dados.get("exige_cuidado_especial", False))

        return Equipamento.objects.create(
            solicitacao=solicitacao,
            tipo=tipo,
            marca=(dados.get("marca") or "").strip(),
            modelo=(dados.get("modelo") or "").strip(),
            estado_conservacao=(dados.get("estado_conservacao") or "").strip(),
            peso_estimado=peso_val,
            tempo_uso_anos=tempo_val,
            exige_cuidado_especial=exige_cuidado,
            status=StatusEquipamento.SOLICITADO,
        )

    @classmethod
    def remover_equipamento(
        cls,
        solicitacao_id: int,
        equipamento_id: int,
        doador: Usuario,
    ) -> None:
        try:
            solicitacao = SolicitacaoDescarte.objects.get(pk=solicitacao_id, doador=doador)
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status != StatusSolicitacao.RASCUNHO:
            raise SolicitacaoBloqueada("Não é permitido remover equipamentos após o agendamento.")

        try:
            equipamento = Equipamento.objects.get(pk=equipamento_id, solicitacao=solicitacao)
        except Equipamento.DoesNotExist as exc:
            raise EquipamentoNaoEncontrado("Equipamento não encontrado.") from exc

        equipamento.delete()

    @classmethod
    def agendar_coleta(
        cls,
        solicitacao_id: int,
        doador: Usuario,
        data_desejada: date,
        periodo: str,
        cooperativa_id: int | None = None,
    ) -> SolicitacaoDescarte:
        try:
            solicitacao = SolicitacaoDescarte.objects.prefetch_related("equipamentos").get(
                pk=solicitacao_id,
                doador=doador,
            )
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status != StatusSolicitacao.RASCUNHO:
            raise SolicitacaoBloqueada("Apenas solicitações em rascunho podem ser agendadas pela primeira vez.")

        if not solicitacao.equipamentos.exists():
            raise SolicitacaoSemEquipamentos("Adicione ao menos um equipamento antes de agendar a coleta.")

        hoje = timezone.localdate()
        if data_desejada < hoje:
            raise DataInvalida("A data de agendamento não pode ser anterior à data de hoje.")

        cooperativa_obj = None
        if cooperativa_id:
            try:
                cooperativa_obj = PerfilCooperativa.objects.get(pk=cooperativa_id, usuario__is_active=True)
            except PerfilCooperativa.DoesNotExist as exc:
                raise CooperativaIncompativel("Cooperativa selecionada não existe ou está inativa.") from exc

            tipos_solicitados = set(solicitacao.equipamentos.values_list("tipo", flat=True))
            tipos_aceitos = set(cooperativa_obj.tipos_equipamento_aceitos or [])
            if not tipos_solicitados.issubset(tipos_aceitos):
                raise CooperativaIncompativel("A cooperativa escolhida não aceita todos os tipos de equipamentos desta solicitação.")

        solicitacao.data_agendamento = data_desejada
        solicitacao.periodo_agendamento = periodo
        solicitacao.cooperativa_escolhida = cooperativa_obj
        solicitacao.status = StatusSolicitacao.AGENDADA
        solicitacao.save(update_fields=["data_agendamento", "periodo_agendamento", "cooperativa_escolhida", "status", "updated_at"])

        return solicitacao

    @classmethod
    def reagendar_coleta(
        cls,
        solicitacao_id: int,
        doador: Usuario,
        nova_data: date,
        novo_periodo: str,
    ) -> SolicitacaoDescarte:
        try:
            solicitacao = SolicitacaoDescarte.objects.get(pk=solicitacao_id, doador=doador)
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status not in (StatusSolicitacao.AGENDADA, StatusSolicitacao.ACEITA):
            raise OperacaoNaoPermitida("A solicitação não pode ser remarcada neste status.")

        if nova_data < timezone.localdate():
            raise DataInvalida("A nova data não pode ser anterior à data atual.")

        solicitacao.data_agendamento = nova_data
        solicitacao.periodo_agendamento = novo_periodo
        solicitacao.save(update_fields=["data_agendamento", "periodo_agendamento", "updated_at"])

        return solicitacao

    @classmethod
    def cancelar_solicitacao(
        cls,
        solicitacao_id: int,
        doador: Usuario,
    ) -> SolicitacaoDescarte:
        try:
            solicitacao = SolicitacaoDescarte.objects.get(pk=solicitacao_id, doador=doador)
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc

        if solicitacao.status in (StatusSolicitacao.COLETADA, StatusSolicitacao.CANCELADA):
            raise OperacaoNaoPermitida("Solicitações já coletadas ou canceladas não podem ser alteradas.")

        solicitacao.status = StatusSolicitacao.CANCELADA
        solicitacao.save(update_fields=["status", "updated_at"])

        return solicitacao

    @classmethod
    def listar_solicitacoes_doador(
        cls,
        doador: Usuario,
        filtros: dict[str, Any] | None = None,
    ) -> QuerySet[SolicitacaoDescarte]:
        filtros = filtros or {}
        qs = (
            SolicitacaoDescarte.objects.filter(doador=doador)
            .select_related("endereco_coleta", "cooperativa_escolhida")
            .prefetch_related("equipamentos")
        )

        codigo = filtros.get("codigo")
        if codigo:
            qs = qs.filter(pk=codigo)

        status_filtro = filtros.get("status")
        if status_filtro:
            qs = qs.filter(status=status_filtro)

        tipo_equipamento = filtros.get("tipo_equipamento")
        if tipo_equipamento:
            qs = qs.filter(equipamentos__tipo=tipo_equipamento).distinct()

        data_inicio = filtros.get("data_inicio")
        if data_inicio:
            qs = qs.filter(data_agendamento__gte=data_inicio)

        data_fim = filtros.get("data_fim")
        if data_fim:
            qs = qs.filter(data_agendamento__lte=data_fim)

        return qs

    @classmethod
    def obter_detalhe_doador(cls, solicitacao_id: int, doador: Usuario) -> SolicitacaoDescarte:
        try:
            return (
                SolicitacaoDescarte.objects.select_related("endereco_coleta", "cooperativa_escolhida")
                .prefetch_related("equipamentos")
                .get(pk=solicitacao_id, doador=doador)
            )
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise SolicitacaoNaoEncontrada("Solicitação não encontrada.") from exc
