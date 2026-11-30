from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views import View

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
from solicitacoes.forms import (
    AgendamentoForm,
    EquipamentoForm,
    ReagendamentoForm,
    SolicitacaoFiltroForm,
)
from solicitacoes.models import StatusSolicitacao
from solicitacoes.services import SolicitacaoService


class SolicitacaoListView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        form = SolicitacaoFiltroForm(request.GET or None)
        filtros = {}
        if form.is_valid():
            filtros = form.get_filtros()

        solicitacoes = SolicitacaoService.listar_solicitacoes_doador(request.user, filtros)
        return render(
            request,
            "solicitacoes/lista.html",
            {
                "solicitacoes": solicitacoes,
                "form": form,
            },
        )


class SolicitacaoCreateView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            solicitacao = SolicitacaoService.criar_rascunho(request.user)
        except DadosInvalidos as exc:
            messages.error(request, str(exc))
            return redirect("contas:perfil")

        messages.info(request, f"Rascunho de solicitação #{solicitacao.id} criado. Adicione os equipamentos a descartar.")
        return redirect("solicitacoes:detalhe", pk=solicitacao.id)


class SolicitacaoDetailView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        try:
            solicitacao = SolicitacaoService.obter_detalhe_doador(pk, request.user)
        except SolicitacaoNaoEncontrada as exc:
            raise Http404("Solicitação não encontrada.") from exc

        equipamento_form = EquipamentoForm()
        agendamento_form = AgendamentoForm()
        reagendamento_form = ReagendamentoForm()

        return render(
            request,
            "solicitacoes/detalhe.html",
            {
                "solicitacao": solicitacao,
                "equipamento_form": equipamento_form,
                "agendamento_form": agendamento_form,
                "reagendamento_form": reagendamento_form,
            },
        )


class EquipamentoAddView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        form = EquipamentoForm(request.POST)
        if not form.is_valid():
            for field, errs in form.errors.items():
                messages.error(request, f"{field}: {errs[0]}")
            return redirect("solicitacoes:detalhe", pk=pk)

        try:
            equipamento = SolicitacaoService.adicionar_equipamento(
                solicitacao_id=pk,
                doador=request.user,
                dados=form.cleaned_data,
            )
            messages.success(request, f"Equipamento '{equipamento.get_tipo_display()}' adicionado à solicitação.")
        except (SolicitacaoNaoEncontrada, SolicitacaoBloqueada, DadosInvalidos) as exc:
            messages.error(request, str(exc))

        return redirect("solicitacoes:detalhe", pk=pk)


class EquipamentoRemoveView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int, equip_pk: int) -> HttpResponse:
        try:
            SolicitacaoService.remover_equipamento(
                solicitacao_id=pk,
                equipamento_id=equip_pk,
                doador=request.user,
            )
            messages.success(request, "Equipamento removido da solicitação.")
        except (SolicitacaoNaoEncontrada, EquipamentoNaoEncontrado, SolicitacaoBloqueada) as exc:
            messages.error(request, str(exc))

        return redirect("solicitacoes:detalhe", pk=pk)


class SolicitacaoAgendarView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        form = AgendamentoForm(request.POST)
        if not form.is_valid():
            for err in form.errors.values():
                messages.error(request, err[0])
            return redirect("solicitacoes:detalhe", pk=pk)

        coop_id = form.cleaned_data["cooperativa_escolhida"].id if form.cleaned_data.get("cooperativa_escolhida") else None

        try:
            SolicitacaoService.agendar_coleta(
                solicitacao_id=pk,
                doador=request.user,
                data_desejada=form.cleaned_data["data_agendamento"],
                periodo=form.cleaned_data["periodo_agendamento"],
                cooperativa_id=coop_id,
            )
            messages.success(request, "Coleta agendada com sucesso! Aguarde o aceite por uma cooperativa.")
        except (SolicitacaoNaoEncontrada, SolicitacaoSemEquipamentos, DataInvalida, CooperativaIncompativel, SolicitacaoBloqueada) as exc:
            messages.error(request, str(exc))

        return redirect("solicitacoes:detalhe", pk=pk)


class SolicitacaoReagendarView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        form = ReagendamentoForm(request.POST)
        if not form.is_valid():
            for err in form.errors.values():
                messages.error(request, err[0])
            return redirect("solicitacoes:detalhe", pk=pk)

        try:
            SolicitacaoService.reagendar_coleta(
                solicitacao_id=pk,
                doador=request.user,
                nova_data=form.cleaned_data["nova_data"],
                novo_periodo=form.cleaned_data["novo_periodo"],
            )
            messages.success(request, "Coleta remarcada com sucesso!")
        except (SolicitacaoNaoEncontrada, OperacaoNaoPermitida, DataInvalida) as exc:
            messages.error(request, str(exc))

        return redirect("solicitacoes:detalhe", pk=pk)


class SolicitacaoCancelarView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        try:
            SolicitacaoService.cancelar_solicitacao(solicitacao_id=pk, doador=request.user)
            messages.info(request, "Solicitação de descarte cancelada.")
        except (SolicitacaoNaoEncontrada, OperacaoNaoPermitida) as exc:
            messages.error(request, str(exc))

        return redirect("solicitacoes:detalhe", pk=pk)
