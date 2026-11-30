from django.urls import path

from solicitacoes.views import (
    EquipamentoAddView,
    EquipamentoRemoveView,
    SolicitacaoAgendarView,
    SolicitacaoCancelarView,
    SolicitacaoCreateView,
    SolicitacaoDetailView,
    SolicitacaoListView,
    SolicitacaoReagendarView,
)

app_name = "solicitacoes"

urlpatterns = [
    path("", SolicitacaoListView.as_view(), name="lista"),
    path("nova/", SolicitacaoCreateView.as_view(), name="criar"),
    path("<int:pk>/", SolicitacaoDetailView.as_view(), name="detalhe"),
    path("<int:pk>/equipamentos/adicionar/", EquipamentoAddView.as_view(), name="adicionar_equipamento"),
    path("<int:pk>/equipamentos/<int:equip_pk>/remover/", EquipamentoRemoveView.as_view(), name="remover_equipamento"),
    path("<int:pk>/agendar/", SolicitacaoAgendarView.as_view(), name="agendar"),
    path("<int:pk>/reagendar/", SolicitacaoReagendarView.as_view(), name="reagendar"),
    path("<int:pk>/cancelar/", SolicitacaoCancelarView.as_view(), name="cancelar"),
]
