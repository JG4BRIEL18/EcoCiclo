from decimal import Decimal
from django.test import TestCase
from django.urls import reverse

from contas.models import PerfilCooperativa, TipoUsuario, Usuario
from contas.services import UsuarioService
from cooperativas.services import CooperativaService, calcular_distancia_km


class CooperativaServiceTestCase(TestCase):
    def setUp(self):
        self.endereco_base = {
            "cep": "57000-000",
            "logradouro": "Rua Central",
            "numero": "100",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        self.coop1 = UsuarioService.cadastrar_cooperativa(
            razao_social="Cooperativa Recicla Maceió",
            cnpj="11.222.333/0001-81",
            email="coop1@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-1111",
            horario_atendimento="08h às 17h",
            tipos_aceitos=["celular", "computador"],
            endereco_dados=self.endereco_base,
            latitude=Decimal("-9.649800"),
            longitude=Decimal("-35.708900"),
        )
        self.coop2 = UsuarioService.cadastrar_cooperativa(
            razao_social="EcoPonto Arapiraca",
            cnpj="22.333.444/0001-81",
            email="coop2@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3522-2222",
            horario_atendimento="08h às 18h",
            tipos_aceitos=["bateria", "eletrodomestico"],
            endereco_dados={
                "cep": "57300-000",
                "logradouro": "Rua do Comércio",
                "numero": "50",
                "bairro": "Brasília",
                "municipio": "Arapiraca",
                "estado": "AL",
            },
            latitude=Decimal("-9.751700"),
            longitude=Decimal("-36.660600"),
        )

    def test_busca_por_tipo_equipamento(self):
        resultados = CooperativaService.buscar_cooperativas({"tipo_equipamento": "bateria"})
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["razao_social"], "EcoPonto Arapiraca")

    def test_busca_por_municipio(self):
        resultados = CooperativaService.buscar_cooperativas({"municipio": "Maceió"})
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["razao_social"], "Cooperativa Recicla Maceió")

    def test_busca_nao_contem_credenciais(self):
        resultados = CooperativaService.buscar_cooperativas()
        for r in resultados:
            self.assertNotIn("email", r)
            self.assertNotIn("password", r)
            self.assertNotIn("senha", r)

    def test_calculo_distancia_e_ordenacao(self):
        # Origem próxima de Maceió: (-9.6500, -35.7000)
        origem_lat = -9.650000
        origem_lon = -35.700000
        resultados = CooperativaService.buscar_cooperativas(
            origem_lat=origem_lat,
            origem_lon=origem_lon,
        )
        self.assertEqual(len(resultados), 2)
        # Recicla Maceió deve ser mais próxima que Arapiraca
        self.assertLess(resultados[0]["distancia_km"], resultados[1]["distancia_km"])
        self.assertEqual(resultados[0]["razao_social"], "Cooperativa Recicla Maceió")

    def test_cooperativa_inativada_nao_aparece(self):
        self.coop1.is_active = False
        self.coop1.save()
        resultados = CooperativaService.buscar_cooperativas()
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["razao_social"], "EcoPonto Arapiraca")


class CooperativaViewsTestCase(TestCase):
    def setUp(self):
        self.endereco_base = {
            "cep": "57000-000",
            "logradouro": "Rua Central",
            "numero": "100",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        self.doador = UsuarioService.cadastrar_doador_pf(
            nome="Doador Teste",
            email="doador@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-0000",
            endereco_dados=self.endereco_base,
        )
        self.coop = UsuarioService.cadastrar_cooperativa(
            razao_social="Cooperativa Verde",
            cnpj="11.222.333/0001-81",
            email="verde@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-1111",
            horario_atendimento="08h às 17h",
            tipos_aceitos=["celular"],
            endereco_dados=self.endereco_base,
            latitude=Decimal("-9.649800"),
            longitude=Decimal("-35.708900"),
        )

    def test_visitante_redirecionado_para_login(self):
        response = self.client.get(reverse("cooperativas:busca"))
        self.assertRedirects(response, f"{reverse('contas:login')}?next={reverse('cooperativas:busca')}")

    def test_doador_autenticado_acessa_busca(self):
        self.client.login(username="doador@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("cooperativas:busca"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cooperativa Verde")

    def test_detalhe_cooperativa_inexistente_retorna_404(self):
        self.client.login(username="doador@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("cooperativas:detalhe", kwargs={"pk": 9999}))
        self.assertEqual(response.status_code, 404)
