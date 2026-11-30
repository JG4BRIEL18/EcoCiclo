from django.urls import path

from contas.views import (
    CooperativaRegistroView,
    DoadorPFRegistroView,
    DoadorPJRegistroView,
    InativarContaView,
    LoginView,
    LogoutView,
    PerfilView,
)

app_name = "contas"

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("cadastro/doador/", DoadorPFRegistroView.as_view(), name="cadastro_doador_pf"),
    path("cadastro/empresa/", DoadorPJRegistroView.as_view(), name="cadastro_doador_pj"),
    path("cadastro/cooperativa/", CooperativaRegistroView.as_view(), name="cadastro_cooperativa"),
    path("perfil/", PerfilView.as_view(), name="perfil"),
    path("inativar/", InativarContaView.as_view(), name="inativar"),
]
