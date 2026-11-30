from typing import Any
from django.db.models import Count
from django.utils import timezone

from contas.exceptions import AcessoNegado
from contas.models import TipoUsuario, Usuario
from coletas.models import ConfirmacaoColeta, RotaColeta, StatusRota
from coletas.services import ColetaService
from solicitacoes.models import Equipamento, SolicitacaoDescarte, StatusSolicitacao


class PainelService:
    @classmethod
    def obter_dados_painel(cls, usuario: Usuario) -> dict[str, Any]:
        if not usuario.is_active:
            raise AcessoNegado("Esta conta está inativa ou foi anonimizada.")

        if usuario.tipo == TipoUsuario.COOPERATIVA:
            return cls.obter_dados_cooperativa(usuario)
        elif usuario.tipo in (TipoUsuario.DOADOR_PF, TipoUsuario.DOADOR_PJ):
            return cls.obter_dados_doador(usuario)
        else:
            raise AcessoNegado("Tipo de usuário inválido.")

    @classmethod
    def obter_dados_doador(cls, usuario: Usuario) -> dict[str, Any]:
        totais_status = {status: 0 for status in StatusSolicitacao}
        contagens = (
            SolicitacaoDescarte.objects.filter(doador=usuario)
            .values("status")
            .annotate(total=Count("id"))
        )
        for item in contagens:
            st = item["status"]
            if st in totais_status:
                totais_status[st] = item["total"]

        total_equipamentos = Equipamento.objects.filter(solicitacao__doador=usuario).count()

        hoje = timezone.localdate()
        proxima_coleta = (
            SolicitacaoDescarte.objects.filter(
                doador=usuario,
                status__in=[StatusSolicitacao.AGENDADA, StatusSolicitacao.ACEITA],
                data_agendamento__gte=hoje,
            )
            .order_by("data_agendamento", "id")
            .first()
        )

        ultimas_solicitacoes = (
            SolicitacaoDescarte.objects.filter(doador=usuario)
            .prefetch_related("equipamentos")
            .order_by("-data_solicitacao", "-id")[:5]
        )

        return {
            "totais_status": totais_status,
            "total_equipamentos": total_equipamentos,
            "proxima_coleta": proxima_coleta,
            "ultimas_solicitacoes": ultimas_solicitacoes,
        }

    @classmethod
    def obter_dados_cooperativa(cls, usuario: Usuario) -> dict[str, Any]:
        if not hasattr(usuario, "perfil_cooperativa"):
            raise AcessoNegado("Perfil de cooperativa não encontrado.")

        cooperativa = usuario.perfil_cooperativa
        solicitacoes_abertas_disponiveis = ColetaService.listar_solicitacoes_abertas(cooperativa).count()
        rotas_em_andamento = RotaColeta.objects.filter(
            cooperativa=cooperativa,
            status=StatusRota.EM_ANDAMENTO,
        ).count()
        coletas_confirmadas = ConfirmacaoColeta.objects.filter(cooperativa=cooperativa).count()

        hoje = timezone.localdate()
        proximas_rotas = (
            RotaColeta.objects.filter(cooperativa=cooperativa, data_rota__gte=hoje)
            .prefetch_related("paradas__solicitacao")
            .order_by("data_rota", "id")[:5]
        )

        return {
            "solicitacoes_abertas_disponiveis": solicitacoes_abertas_disponiveis,
            "rotas_em_andamento": rotas_em_andamento,
            "coletas_confirmadas": coletas_confirmadas,
            "proximas_rotas": proximas_rotas,
        }
