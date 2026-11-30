import json
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View

from cooperativas.exceptions import CooperativaNaoEncontrada
from cooperativas.forms import CooperativaBuscaForm
from cooperativas.services import CooperativaService


class CooperativaBuscaView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        form = CooperativaBuscaForm(request.GET or None)
        filtros = {}
        origem_lat = None
        origem_lon = None

        if form.is_valid():
            filtros = form.get_filtros()
            origem_lat = form.cleaned_data.get("latitude_origem")
            origem_lon = form.cleaned_data.get("longitude_origem")

        cooperativas = CooperativaService.buscar_cooperativas(
            filtros=filtros,
            origem_lat=origem_lat,
            origem_lon=origem_lon,
        )

        # Preparar GeoJSON ou lista de marcadores para o mapa
        marcadores = [
            {
                "id": c["id"],
                "nome": c["razao_social"],
                "endereco": c["endereco_completo"],
                "telefone": c["telefone"],
                "horario": c["horario_atendimento"],
                "lat": c["latitude"],
                "lng": c["longitude"],
            }
            for c in cooperativas
            if c["latitude"] is not None and c["longitude"] is not None
        ]

        return render(
            request,
            "cooperativas/busca.html",
            {
                "form": form,
                "cooperativas": cooperativas,
                "marcadores_json": json.dumps(marcadores),
                "total_encontradas": len(cooperativas),
            },
        )


class CooperativaDetalheView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        try:
            detalhe = CooperativaService.obter_detalhe_publico(pk)
        except CooperativaNaoEncontrada as exc:
            raise Http404("Cooperativa não encontrada.") from exc

        return render(request, "cooperativas/detalhe.html", {"cooperativa": detalhe})
