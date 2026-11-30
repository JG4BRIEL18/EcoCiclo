from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views import View

from contas.models import TipoUsuario
from coletas.exceptions import (
    AcessoNegado,
    ComprovanteNaoEncontrado,
    DadosInvalidos,
    JustificativaObrigatoria,
    RotaNaoEncontrada,
    SolicitacaoInvalidaParaRota,
    SolicitacaoNaoDisponivel,
)
from coletas.forms import ConfirmacaoColetaForm, RotaCreateForm
from coletas.models import RotaColeta
from coletas.services import ColetaService
from solicitacoes.models import SolicitacaoDescarte, StatusSolicitacao


class BaseCooperativaView(LoginRequiredMixin, View):
    def dispatch(self, request: HttpRequest, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.tipo != TipoUsuario.COOPERATIVA or not hasattr(request.user, "perfil_cooperativa"):
            messages.error(request, "Acesso restrito a cooperativas homologadas.")
            return redirect("contas:perfil")
        return super().dispatch(request, *args, **kwargs)


class SolicitacoesAbertasListView(BaseCooperativaView):
    def get(self, request: HttpRequest) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        solicitacoes = ColetaService.listar_solicitacoes_abertas(coop)
        return render(
            request,
            "coletas/solicitacoes_abertas.html",
            {
                "solicitacoes": solicitacoes,
                "cooperativa": coop,
            },
        )


class SolicitacaoAceitarView(BaseCooperativaView):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        try:
            ColetaService.aceitar_solicitacao(pk, coop)
            messages.success(request, f"Solicitação #{pk} aceita com sucesso! Os dados completos de endereço e telefone foram liberados.")
        except (SolicitacaoNaoDisponivel, AcessoNegado) as exc:
            messages.error(request, str(exc))

        return redirect("coletas:solicitacoes_abertas")


class SolicitacaoRecusarView(BaseCooperativaView):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        try:
            ColetaService.recusar_solicitacao_direcionada(pk, coop)
            messages.info(request, f"Solicitação #{pk} recusada e devolvida para a fila aberta geral.")
        except (SolicitacaoNaoDisponivel, AcessoNegado) as exc:
            messages.error(request, str(exc))

        return redirect("coletas:solicitacoes_abertas")


class RotaListView(BaseCooperativaView):
    def get(self, request: HttpRequest) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        rotas = RotaColeta.objects.filter(cooperativa=coop).prefetch_related("paradas__solicitacao")
        return render(request, "coletas/rotas_lista.html", {"rotas": rotas})


class RotaCreateView(BaseCooperativaView):
    def get(self, request: HttpRequest) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        data_param = request.GET.get("data_rota")
        data_rota = None
        if data_param:
            try:
                data_rota = timezone.datetime.strptime(data_param, "%Y-%m-%d").date()
            except ValueError:
                data_rota = None

        solicitacoes_disponiveis = SolicitacaoDescarte.objects.filter(
            atendimento__cooperativa=coop,
            status=StatusSolicitacao.ACEITA,
        )
        if data_rota:
            solicitacoes_disponiveis = solicitacoes_disponiveis.filter(data_agendamento=data_rota)

        return render(
            request,
            "coletas/rota_form.html",
            {
                "solicitacoes_disponiveis": solicitacoes_disponiveis,
                "data_rota": data_rota,
            },
        )

    def post(self, request: HttpRequest) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        data_rota_str = request.POST.get("data_rota")
        coletor = request.POST.get("coletor_responsavel", "").strip()
        solicitacao_ids = request.POST.getlist("solicitacoes")

        if not data_rota_str or not coletor or not solicitacao_ids:
            messages.error(request, "Preencha a data, o coletor e selecione ao menos uma solicitação.")
            return redirect("coletas:rota_criar")

        try:
            data_rota = timezone.datetime.strptime(data_rota_str, "%Y-%m-%d").date()
            sol_ids = [int(sid) for sid in solicitacao_ids]
            rota = ColetaService.montar_rota(
                cooperativa=coop,
                data_rota=data_rota,
                coletor=coletor,
                solicitacao_ids_ordenados=sol_ids,
            )
            messages.success(request, f"Rota #{rota.id} criada com sucesso para o dia {rota.data_rota.strftime('%d/%m/%Y')}!")
            return redirect("coletas:rota_detalhe", pk=rota.id)
        except (DadosInvalidos, SolicitacaoInvalidaParaRota, ValueError) as exc:
            messages.error(request, str(exc))
            return redirect("coletas:rota_criar")


class RotaDetailView(BaseCooperativaView):
    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        try:
            rota = RotaColeta.objects.prefetch_related(
                "paradas__solicitacao__endereco_coleta",
                "paradas__solicitacao__equipamentos",
            ).get(pk=pk, cooperativa=coop)
        except RotaColeta.DoesNotExist as exc:
            raise Http404("Rota não encontrada.") from exc

        return render(request, "coletas/rota_detalhe.html", {"rota": rota})


class RotaReordenarView(BaseCooperativaView):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        paradas_ordenadas = request.POST.getlist("paradas_ordem")

        try:
            ids = [int(pid) for pid in paradas_ordenadas]
            ColetaService.reordenar_paradas(pk, coop, ids)
            messages.success(request, "Ordem das paradas atualizada com sucesso.")
        except (RotaNaoEncontrada, DadosInvalidos, ValueError) as exc:
            messages.error(request, str(exc))

        return redirect("coletas:rota_detalhe", pk=pk)


class ConfirmacaoColetaView(BaseCooperativaView):
    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        try:
            solicitacao = SolicitacaoDescarte.objects.prefetch_related("equipamentos").get(
                pk=pk,
                atendimento__cooperativa=coop,
            )
        except SolicitacaoDescarte.DoesNotExist as exc:
            raise Http404("Solicitação não encontrada.") from exc

        form = ConfirmacaoColetaForm(initial={"data_hora_coleta": timezone.now()})
        return render(
            request,
            "coletas/confirmacao_form.html",
            {
                "solicitacao": solicitacao,
                "form": form,
            },
        )

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        coop = request.user.perfil_cooperativa
        form = ConfirmacaoColetaForm(request.POST)
        if not form.is_valid():
            for err in form.errors.values():
                messages.error(request, err[0])
            return redirect("coletas:confirmar", pk=pk)

        equipamentos_selecionados = request.POST.getlist("equipamentos_recolhidos")
        eq_ids = [int(eid) for eid in equipamentos_selecionados]

        try:
            comprovante = ColetaService.confirmar_coleta(
                solicitacao_id=pk,
                cooperativa=coop,
                coletor=form.cleaned_data["coletor_responsavel"],
                equipamentos_recolhidos_ids=eq_ids,
                data_hora=form.cleaned_data["data_hora_coleta"],
                observacoes=form.cleaned_data.get("observacoes", ""),
            )
            messages.success(request, f"Coleta confirmada com sucesso! Comprovante {comprovante.numero_comprovante} emitido.")
            return redirect("coletas:comprovante", numero=comprovante.numero_comprovante)
        except (SolicitacaoNaoDisponivel, JustificativaObrigatoria, AcessoNegado) as exc:
            messages.error(request, str(exc))
            return redirect("coletas:confirmar", pk=pk)


class ComprovanteDetailView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, numero: str) -> HttpResponse:
        try:
            comprovante = ColetaService.obter_comprovante(numero, request.user)
        except (ComprovanteNaoEncontrado, AcessoNegado) as exc:
            raise Http404("Comprovante não encontrado ou acesso não permitido.") from exc

        return render(request, "coletas/comprovante_detalhe.html", {"comprovante": comprovante})
