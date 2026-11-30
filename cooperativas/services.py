import math
from decimal import Decimal
from typing import Any

from contas.models import PerfilCooperativa
from cooperativas.exceptions import CooperativaNaoEncontrada, CoordenadasInvalidas


def calcular_distancia_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calcula a distância em quilômetros entre duas coordenadas usando Haversine."""
    raio_terra = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(raio_terra * c, 2)


class CooperativaService:
    @classmethod
    def buscar_cooperativas(
        cls,
        filtros: dict[str, Any] | None = None,
        origem_lat: float | Decimal | None = None,
        origem_lon: float | Decimal | None = None,
    ) -> list[dict[str, Any]]:
        filtros = filtros or {}
        qs = PerfilCooperativa.objects.filter(usuario__is_active=True).select_related("endereco")

        municipio = filtros.get("municipio")
        if municipio:
            qs = qs.filter(endereco__municipio__icontains=str(municipio).strip())

        bairro = filtros.get("bairro")
        if bairro:
            qs = qs.filter(endereco__bairro__icontains=str(bairro).strip())

        cep = filtros.get("cep")
        if cep:
            cep_limpo = str(cep).replace("-", "").strip()
            qs = qs.filter(endereco__cep__icontains=cep_limpo)

        tipo_equipamento = filtros.get("tipo_equipamento")

        resultados: list[dict[str, Any]] = []

        for coop in qs:
            tipos_aceitos = coop.tipos_equipamento_aceitos or []
            if tipo_equipamento and tipo_equipamento not in tipos_aceitos:
                continue

            end = coop.endereco
            distancia = None

            if (
                origem_lat is not None
                and origem_lon is not None
                and end.latitude is not None
                and end.longitude is not None
            ):
                try:
                    distancia = calcular_distancia_km(
                        float(origem_lat),
                        float(origem_lon),
                        float(end.latitude),
                        float(end.longitude),
                    )
                except (ValueError, TypeError):
                    distancia = None

            resultados.append(
                {
                    "id": coop.id,
                    "razao_social": coop.razao_social,
                    "cnpj": coop.cnpj,
                    "telefone": coop.usuario.telefone,
                    "horario_atendimento": coop.horario_atendimento,
                    "tipos_equipamento_aceitos": tipos_aceitos,
                    "endereco_completo": str(end),
                    "municipio": end.municipio,
                    "bairro": end.bairro,
                    "cep": end.cep,
                    "latitude": float(end.latitude) if end.latitude is not None else None,
                    "longitude": float(end.longitude) if end.longitude is not None else None,
                    "distancia_km": distancia,
                }
            )

        if origem_lat is not None and origem_lon is not None:
            resultados.sort(key=lambda x: (x["distancia_km"] is None, x["distancia_km"] or 0))
        else:
            resultados.sort(key=lambda x: x["razao_social"].lower())

        return resultados

    @classmethod
    def obter_detalhe_publico(cls, cooperativa_id: int) -> dict[str, Any]:
        try:
            coop = PerfilCooperativa.objects.select_related("endereco", "usuario").get(
                pk=cooperativa_id,
                usuario__is_active=True,
            )
        except PerfilCooperativa.DoesNotExist as exc:
            raise CooperativaNaoEncontrada("Cooperativa não encontrada ou inativa.") from exc

        end = coop.endereco
        return {
            "id": coop.id,
            "razao_social": coop.razao_social,
            "cnpj": coop.cnpj,
            "telefone": coop.usuario.telefone,
            "horario_atendimento": coop.horario_atendimento,
            "tipos_equipamento_aceitos": coop.tipos_equipamento_aceitos or [],
            "endereco_completo": str(end),
            "municipio": end.municipio,
            "bairro": end.bairro,
            "cep": end.cep,
            "latitude": float(end.latitude) if end.latitude is not None else None,
            "longitude": float(end.longitude) if end.longitude is not None else None,
        }

    @classmethod
    def atualizar_geolocalizacao(
        cls,
        cooperativa_id: int,
        latitude: float | Decimal,
        longitude: float | Decimal,
    ) -> None:
        try:
            coop = PerfilCooperativa.objects.select_related("endereco").get(pk=cooperativa_id)
        except PerfilCooperativa.DoesNotExist as exc:
            raise CooperativaNaoEncontrada("Cooperativa não encontrada.") from exc

        lat = float(latitude)
        lon = float(longitude)
        if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
            raise CoordenadasInvalidas("Coordenadas geográficas fora dos limites válidos.")

        coop.endereco.latitude = Decimal(str(round(lat, 6)))
        coop.endereco.longitude = Decimal(str(round(lon, 6)))
        coop.endereco.save(update_fields=["latitude", "longitude"])
