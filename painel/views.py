from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from painel.services import PainelService


class PainelView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        dados = PainelService.obter_dados_painel(request.user)
        context = {**dados, "dados": dados}
        return render(request, "painel/inicio.html", context)
