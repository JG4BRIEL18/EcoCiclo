from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from contas.services import UsuarioService
from solicitacoes.exceptions import (
    DadosInvalidos,
    DataInvalida,
    OperacaoNaoPermitida,
    SolicitacaoNaoEncontrada,
    SolicitacaoSemEquipamentos,
)
from solicitacoes.models import (
    Equipamento,
    PeriodoColeta,
    SolicitacaoDescarte,
    StatusSolicitacao,
    TipoEquipamento,
)
from solicitacoes.services import SolicitacaoService


class SolicitacaoServiceTestCase(TestCase):
    def setUp(self):
        self.endereco_base = {
            "cep": "57000-000",
            "logradouro": "Rua Central",
            "numero": "100",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        self.doador1 = UsuarioService.cadastrar_doador_pf(
            nome="Doador Um",
            email="doador1@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-1111",
            endereco_dados=self.endereco_base,
        )
        self.doador2 = UsuarioService.cadastrar_doador_pf(
            nome="Doador Dois",
            email="doador2@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-2222",
            endereco_dados=self.endereco_base,
        )

    def test_criar_rascunho_sucesso(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        self.assertEqual(solicitacao.doador, self.doador1)
        self.assertEqual(solicitacao.status, StatusSolicitacao.RASCUNHO)

    def test_inclusao_equipamento_sem_peso_e_sem_tempo_rejeitada(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        with self.assertRaises(DadosInvalidos):
            SolicitacaoService.adicionar_equipamento(
                solicitacao.id,
                self.doador1,
                {"tipo": TipoEquipamento.CELULAR, "peso_estimado": None, "tempo_uso_anos": None},
            )

    def test_bateria_marca_cuidado_especial_automaticamente(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        equip = SolicitacaoService.adicionar_equipamento(
            solicitacao.id,
            self.doador1,
            {"tipo": TipoEquipamento.BATERIA, "peso_estimado": Decimal("0.5")},
        )
        self.assertTrue(equip.exige_cuidado_especial)

    def test_agendar_solicitacao_sem_equipamentos_falha(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        data_futura = timezone.localdate() + timedelta(days=2)
        with self.assertRaises(SolicitacaoSemEquipamentos):
            SolicitacaoService.agendar_coleta(
                solicitacao.id,
                self.doador1,
                data_desejada=data_futura,
                periodo=PeriodoColeta.MANHA,
            )

    def test_agendar_com_data_retroativa_falha(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            solicitacao.id,
            self.doador1,
            {"tipo": TipoEquipamento.COMPUTADOR, "peso_estimado": Decimal("3.0")},
        )
        data_passada = timezone.localdate() - timedelta(days=1)
        with self.assertRaises(DataInvalida):
            SolicitacaoService.agendar_coleta(
                solicitacao.id,
                self.doador1,
                data_desejada=data_passada,
                periodo=PeriodoColeta.MANHA,
            )

    def test_reagendar_e_cancelar_solicitacao(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            solicitacao.id,
            self.doador1,
            {"tipo": TipoEquipamento.TELEVISAO, "peso_estimado": Decimal("8.0")},
        )
        data_futura = timezone.localdate() + timedelta(days=3)
        solicitacao = SolicitacaoService.agendar_coleta(
            solicitacao.id,
            self.doador1,
            data_desejada=data_futura,
            periodo=PeriodoColeta.MANHA,
        )
        self.assertEqual(solicitacao.status, StatusSolicitacao.AGENDADA)

        # Reagendar
        nova_data = timezone.localdate() + timedelta(days=5)
        solicitacao = SolicitacaoService.reagendar_coleta(
            solicitacao.id,
            self.doador1,
            nova_data=nova_data,
            novo_periodo=PeriodoColeta.TARDE,
        )
        self.assertEqual(solicitacao.data_agendamento, nova_data)
        self.assertEqual(solicitacao.periodo_agendamento, PeriodoColeta.TARDE)

        # Cancelar
        solicitacao = SolicitacaoService.cancelar_solicitacao(solicitacao.id, self.doador1)
        self.assertEqual(solicitacao.status, StatusSolicitacao.CANCELADA)

    def test_isolamento_solicitacao_outro_doador(self):
        solicitacao = SolicitacaoService.criar_rascunho(self.doador1)
        with self.assertRaises(SolicitacaoNaoEncontrada):
            SolicitacaoService.obter_detalhe_doador(solicitacao.id, self.doador2)


class SolicitacaoViewsTestCase(TestCase):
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
            email="doador_view@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-3333",
            endereco_dados=self.endereco_base,
        )

    def test_criar_rascunho_via_view(self):
        self.client.login(username="doador_view@exemplo.com", password="SenhaForte123!")
        response = self.client.post(reverse("solicitacoes:criar"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(SolicitacaoDescarte.objects.filter(doador=self.doador).exists())

    def test_adicionar_equipamento_via_view(self):
        self.client.login(username="doador_view@exemplo.com", password="SenhaForte123!")
        solicitacao = SolicitacaoService.criar_rascunho(self.doador)

        response = self.client.post(
            reverse("solicitacoes:adicionar_equipamento", kwargs={"pk": solicitacao.id}),
            {
                "tipo": TipoEquipamento.CELULAR,
                "marca": "Apple",
                "modelo": "iPhone 12",
                "peso_estimado": "0.2",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(solicitacao.equipamentos.count(), 1)
