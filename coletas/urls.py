from django.urls import path

from coletas.views import (
    ComprovanteDetailView,
    ConfirmacaoColetaView,
    RotaCreateView,
    RotaDetailView,
    RotaListView,
    RotaReordenarView,
    SolicitacaoAceitarView,
    SolicitacaoRecusarView,
    SolicitacoesAbertasListView,
)

app_name = "coletas"

urlpatterns = [
    path("abertas/", SolicitacoesAbertasListView.as_view(), name="solicitacoes_abertas"),
    path("<int:pk>/aceitar/", SolicitacaoAceitarView.as_view(), name="aceitar"),
    path("<int:pk>/recusar/", SolicitacaoRecusarView.as_view(), name="recusar"),
    path("rotas/", RotaListView.as_view(), name="rotas_lista"),
    path("rotas/nova/", RotaCreateView.as_view(), name="rota_criar"),
    path("rotas/<int:pk>/", RotaDetailView.as_view(), name="rota_detalhe"),
    path("rotas/<int:pk>/reordenar/", RotaReordenarView.as_view(), name="rota_reordenar"),
    path("<int:pk>/confirmar/", ConfirmacaoColetaView.as_view(), name="confirmar"),
    path("comprovantes/<str:numero>/", ComprovanteDetailView.as_view(), name="comprovante"),
]
