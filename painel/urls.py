from django.urls import path
from painel.views import PainelView

app_name = "painel"

urlpatterns = [
    path("", PainelView.as_view(), name="inicio"),
]
