from django.urls import path

from cooperativas.views import CooperativaBuscaView, CooperativaDetalheView

app_name = "cooperativas"

urlpatterns = [
    path("busca/", CooperativaBuscaView.as_view(), name="busca"),
    path("<int:pk>/", CooperativaDetalheView.as_view(), name="detalhe"),
]
