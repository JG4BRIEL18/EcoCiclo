from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from contas.exceptions import AcessoNegado
from contas.services import UsuarioService
from coletas.models import ConfirmacaoColeta, RotaColeta, StatusRota
from coletas.services import ColetaService
from painel.services import PainelService
from solicitacoes.models import (
    Equipamento,
    PeriodoColeta,
    SolicitacaoDescarte,
    StatusSolicitacao,
    TipoEquipamento,
)
from solicitacoes.services import SolicitacaoService


class PainelServiceTestCase(TestCase):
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
        self.coop1_user = UsuarioService.cadastrar_cooperativa(
            razao_social="Cooperativa Alpha",
            cnpj="11.222.333/0001-81",
            email="coop1@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-1111",
            horario_atendimento="08h às 17h",
            tipos_aceitos=["celular", "computador", "bateria"],
            endereco_dados=self.endereco_base,
            latitude=Decimal("-9.649800"),
            longitude=Decimal("-35.708900"),
        )
        self.coop2_user = UsuarioService.cadastrar_cooperativa(
            razao_social="Cooperativa Beta",
            cnpj="22.333.444/0001-81",
            email="coop2@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-2222",
            horario_atendimento="08h às 17h",
            tipos_aceitos=["celular"],
            endereco_dados=self.endereco_base,
            latitude=Decimal("-9.650000"),
            longitude=Decimal("-35.700000"),
        )

    def test_doador_sem_solicitacoes(self):
        dados = PainelService.obter_dados_painel(self.doador2)
        self.assertEqual(dados["total_equipamentos"], 0)
        self.assertIsNone(dados["proxima_coleta"])
        self.assertEqual(len(dados["ultimas_solicitacoes"]), 0)
        for status in StatusSolicitacao:
            self.assertEqual(dados["totais_status"][status], 0)

    def test_doador_com_solicitacoes_em_varios_status(self):
        hoje = timezone.localdate()

        # Rascunho
        s_rascunho = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_rascunho.id,
            self.doador1,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.3")},
        )

        # Agendada futura 1 (daqui a 4 dias)
        s_agendada1 = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_agendada1.id,
            self.doador1,
            {"tipo": TipoEquipamento.COMPUTADOR, "peso_estimado": Decimal("2.5")},
        )
        SolicitacaoService.agendar_coleta(
            s_agendada1.id,
            self.doador1,
            data_desejada=hoje + timedelta(days=4),
            periodo=PeriodoColeta.MANHA,
        )

        # Agendada futura 2 mais próxima (daqui a 2 dias) -> deve ser a proxima_coleta
        s_agendada2 = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_agendada2.id,
            self.doador1,
            {"tipo": TipoEquipamento.BATERIA, "peso_estimado": Decimal("0.5")},
        )
        SolicitacaoService.adicionar_equipamento(
            s_agendada2.id,
            self.doador1,
            {"tipo": TipoEquipamento.CABO, "peso_estimado": Decimal("1.0")},
        )
        SolicitacaoService.agendar_coleta(
            s_agendada2.id,
            self.doador1,
            data_desejada=hoje + timedelta(days=2),
            periodo=PeriodoColeta.TARDE,
        )

        # Cancelada
        s_cancelada = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_cancelada.id,
            self.doador1,
            {"tipo": TipoEquipamento.TELEVISAO, "peso_estimado": Decimal("7.0")},
        )
        SolicitacaoService.cancelar_solicitacao(s_cancelada.id, self.doador1)

        # Coletada
        s_coletada = SolicitacaoService.criar_rascunho(self.doador1)
        eq_coletado = SolicitacaoService.adicionar_equipamento(
            s_coletada.id,
            self.doador1,
            {"tipo": TipoEquipamento.ELETRODOMESTICO, "peso_estimado": Decimal("5.0")},
        )
        SolicitacaoService.agendar_coleta(
            s_coletada.id,
            self.doador1,
            data_desejada=hoje,
            periodo=PeriodoColeta.MANHA,
        )
        ColetaService.aceitar_solicitacao(s_coletada.id, self.coop1_user.perfil_cooperativa)
        ColetaService.confirmar_coleta(
            solicitacao_id=s_coletada.id,
            cooperativa=self.coop1_user.perfil_cooperativa,
            coletor="Carlos Coletor",
            equipamentos_recolhidos_ids=[eq_coletado.id],
            data_hora=timezone.now(),
        )

        dados = PainelService.obter_dados_painel(self.doador1)

        self.assertEqual(dados["totais_status"][StatusSolicitacao.RASCUNHO], 1)
        self.assertEqual(dados["totais_status"][StatusSolicitacao.AGENDADA], 2)
        self.assertEqual(dados["totais_status"][StatusSolicitacao.ACEITA], 0)
        self.assertEqual(dados["totais_status"][StatusSolicitacao.COLETADA], 1)
        self.assertEqual(dados["totais_status"][StatusSolicitacao.CANCELADA], 1)

        # Total de equipamentos = 1 + 1 + 2 + 1 + 1 = 6
        self.assertEqual(dados["total_equipamentos"], 6)

        # Próxima coleta é s_agendada2 (2 dias)
        self.assertIsNotNone(dados["proxima_coleta"])
        self.assertEqual(dados["proxima_coleta"].id, s_agendada2.id)

        # Últimas solicitações limitadas a 5
        self.assertEqual(len(dados["ultimas_solicitacoes"]), 5)

    def test_cooperativa_com_rotas_e_solicitacoes_abertas(self):
        hoje = timezone.localdate()

        # Cria solicitação agendada aberta
        s_aberta = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_aberta.id,
            self.doador1,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.2")},
        )
        SolicitacaoService.agendar_coleta(
            s_aberta.id,
            self.doador1,
            data_desejada=hoje + timedelta(days=1),
            periodo=PeriodoColeta.MANHA,
        )

        # Cria solicitação aceita para rota
        s_aceita = SolicitacaoService.criar_rascunho(self.doador1)
        eq_aceito = SolicitacaoService.adicionar_equipamento(
            s_aceita.id,
            self.doador1,
            {"tipo": TipoEquipamento.COMPUTADOR, "peso_estimado": Decimal("2.0")},
        )
        data_rota = hoje + timedelta(days=2)
        SolicitacaoService.agendar_coleta(
            s_aceita.id,
            self.doador1,
            data_desejada=data_rota,
            periodo=PeriodoColeta.TARDE,
        )
        ColetaService.aceitar_solicitacao(s_aceita.id, self.coop1_user.perfil_cooperativa)

        # Monta rota em andamento para data futura
        rota = ColetaService.montar_rota(
            cooperativa=self.coop1_user.perfil_cooperativa,
            data_rota=data_rota,
            coletor="João Motorista",
            solicitacao_ids_ordenados=[s_aceita.id],
        )

        # Cria rota concluída no passado
        data_passada = hoje - timedelta(days=3)
        s_passada = SolicitacaoService.criar_rascunho(self.doador1)
        eq_passado = SolicitacaoService.adicionar_equipamento(
            s_passada.id,
            self.doador1,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.3")},
        )
        # Salva agendamento direto para simular histórico passado
        s_passada.data_agendamento = data_passada
        s_passada.status = StatusSolicitacao.ACEITA
        s_passada.save()
        from coletas.models import AtendimentoSolicitacao
        AtendimentoSolicitacao.objects.create(
            solicitacao=s_passada,
            cooperativa=self.coop1_user.perfil_cooperativa,
        )
        rota_passada = ColetaService.montar_rota(
            cooperativa=self.coop1_user.perfil_cooperativa,
            data_rota=data_passada,
            coletor="João Motorista",
            solicitacao_ids_ordenados=[s_passada.id],
        )
        rota_passada.status = StatusRota.CONCLUIDA
        rota_passada.save()

        # Confirma coleta da s_passada
        ColetaService.confirmar_coleta(
            solicitacao_id=s_passada.id,
            cooperativa=self.coop1_user.perfil_cooperativa,
            coletor="João Motorista",
            equipamentos_recolhidos_ids=[eq_passado.id],
            data_hora=timezone.now() - timedelta(days=3),
        )

        dados = PainelService.obter_dados_painel(self.coop1_user)

        self.assertEqual(dados["solicitacoes_abertas_disponiveis"], 1)
        self.assertEqual(dados["rotas_em_andamento"], 1)
        self.assertEqual(dados["coletas_confirmadas"], 1)
        self.assertEqual(len(dados["proximas_rotas"]), 1)
        self.assertEqual(dados["proximas_rotas"][0].id, rota.id)

    def test_isolamento_entre_usuarios(self):
        # Doador 1 tem uma solicitação
        s1 = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s1.id,
            self.doador1,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.2")},
        )

        # Doador 2 não deve ver solicitações nem equipamentos do Doador 1
        dados_d2 = PainelService.obter_dados_painel(self.doador2)
        self.assertEqual(dados_d2["total_equipamentos"], 0)
        self.assertEqual(dados_d2["totais_status"][StatusSolicitacao.RASCUNHO], 0)
        self.assertEqual(len(dados_d2["ultimas_solicitacoes"]), 0)

        # Cooperativa 1 cria rota; Cooperativa 2 não deve vê-la em suas métricas
        hoje = timezone.localdate()
        s_coop = SolicitacaoService.criar_rascunho(self.doador1)
        SolicitacaoService.adicionar_equipamento(
            s_coop.id,
            self.doador1,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.2")},
        )
        SolicitacaoService.agendar_coleta(
            s_coop.id,
            self.doador1,
            data_desejada=hoje + timedelta(days=1),
            periodo=PeriodoColeta.MANHA,
        )
        ColetaService.aceitar_solicitacao(s_coop.id, self.coop1_user.perfil_cooperativa)
        ColetaService.montar_rota(
            cooperativa=self.coop1_user.perfil_cooperativa,
            data_rota=hoje + timedelta(days=1),
            coletor="Coletor 1",
            solicitacao_ids_ordenados=[s_coop.id],
        )

        dados_c1 = PainelService.obter_dados_painel(self.coop1_user)
        dados_c2 = PainelService.obter_dados_painel(self.coop2_user)

        self.assertEqual(dados_c1["rotas_em_andamento"], 1)
        self.assertEqual(dados_c2["rotas_em_andamento"], 0)
        self.assertEqual(len(dados_c2["proximas_rotas"]), 0)

    def test_usuario_inativo_ou_invalido_lanca_excecao(self):
        self.doador1.is_active = False
        self.doador1.save()
        with self.assertRaises(AcessoNegado):
            PainelService.obter_dados_painel(self.doador1)

        # Obter dados cooperativa com usuário doador
        with self.assertRaises(AcessoNegado):
            PainelService.obter_dados_cooperativa(self.doador2)


class PainelViewTestCase(TestCase):
    def setUp(self):
        self.endereco_base = {
            "cep": "57000-000",
            "logradouro": "Rua Central",
            "numero": "100",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        self.doador_pf = UsuarioService.cadastrar_doador_pf(
            nome="Doador PF",
            email="doador_pf@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-1111",
            endereco_dados=self.endereco_base,
        )
        self.doador_pj = UsuarioService.cadastrar_doador_pj(
            razao_social="Empresa Doadora",
            cnpj="11.222.333/0001-81",
            email="doador_pj@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-1111",
            endereco_dados=self.endereco_base,
        )
        self.cooperativa = UsuarioService.cadastrar_cooperativa(
            razao_social="Cooperativa Central",
            cnpj="22.333.444/0001-81",
            email="coop_view@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-2222",
            horario_atendimento="08h às 17h",
            tipos_aceitos=["celular", "computador"],
            endereco_dados=self.endereco_base,
        )

    def test_acesso_anonimo_redireciona_para_login(self):
        response = self.client.get(reverse("painel:inicio"))
        self.assertRedirects(response, f'{reverse("contas:login")}?next={reverse("painel:inicio")}')

    def test_acesso_doador_pf(self):
        self.client.login(username="doador_pf@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("painel:inicio"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "painel/inicio.html")
        self.assertContains(response, "Painel do Doador")
        self.assertContains(response, "Rascunhos")
        self.assertContains(response, "Equipamentos")
        self.assertNotContains(response, "Painel da Cooperativa")
        self.assertNotContains(response, "Rotas em Andamento")
        self.assertContains(response, 'href="/painel/"')

    def test_acesso_doador_pj(self):
        self.client.login(username="doador_pj@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("painel:inicio"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Painel do Doador")
        self.assertNotContains(response, "Painel da Cooperativa")

    def test_acesso_cooperativa(self):
        self.client.login(username="coop_view@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("painel:inicio"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "painel/inicio.html")
        self.assertContains(response, "Painel da Cooperativa")
        self.assertContains(response, "Solicitações Abertas")
        self.assertContains(response, "Rotas em Andamento")
        self.assertContains(response, "Coletas Confirmadas")
        self.assertNotContains(response, "Painel do Doador")
        self.assertNotContains(response, "Rascunhos")

    def test_doador_proxima_coleta_exibicao(self):
        # Sem coleta
        self.client.login(username="doador_pf@exemplo.com", password="SenhaForte123!")
        response = self.client.get(reverse("painel:inicio"))
        self.assertContains(response, "Você não possui coletas agendadas no momento.")

        # Com coleta
        hoje = timezone.localdate()
        s = SolicitacaoService.criar_rascunho(self.doador_pf)
        SolicitacaoService.adicionar_equipamento(
            s.id,
            self.doador_pf,
            {"tipo": TipoEquipamento.CELULAR, "peso_estimado": Decimal("0.2")},
        )
        SolicitacaoService.agendar_coleta(
            s.id,
            self.doador_pf,
            data_desejada=hoje + timedelta(days=2),
            periodo=PeriodoColeta.MANHA,
        )

        response2 = self.client.get(reverse("painel:inicio"))
        self.assertContains(response2, "Próxima Coleta Agendada")
        self.assertContains(response2, reverse("solicitacoes:detalhe", kwargs={"pk": s.id}))

