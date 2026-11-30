from django.test import TestCase
from django.urls import reverse

from contas.exceptions import (
    CnpjInvalido,
    CnpjJaCadastrado,
    EmailJaCadastrado,
    EnderecoInvalido,
)
from contas.models import PerfilCooperativa, PerfilDoadorPF, PerfilDoadorPJ, TipoUsuario, Usuario
from contas.services import UsuarioService


class ContasServiceTestCase(TestCase):
    def setUp(self):
        self.endereco_valido = {
            "cep": "57000-000",
            "logradouro": "Rua das Flores",
            "numero": "123",
            "complemento": "Apto 101",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        # CNPJ válido de teste (algoritmo verificador válido)
        self.cnpj_valido = "11.222.333/0001-81"

    def test_cadastro_doador_pf_sucesso(self):
        user = UsuarioService.cadastrar_doador_pf(
            nome="Maria Silva",
            email="maria@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-1111",
            endereco_dados=self.endereco_valido,
        )
        self.assertEqual(user.email, "maria@exemplo.com")
        self.assertEqual(user.tipo, TipoUsuario.DOADOR_PF)
        self.assertTrue(PerfilDoadorPF.objects.filter(usuario=user).exists())
        self.assertEqual(user.perfil_doador_pf.endereco.municipio, "Maceió")

    def test_cadastro_email_duplicado(self):
        UsuarioService.cadastrar_doador_pf(
            nome="Maria Silva",
            email="duplicado@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-1111",
            endereco_dados=self.endereco_valido,
        )
        with self.assertRaises(EmailJaCadastrado):
            UsuarioService.cadastrar_doador_pf(
                nome="Outra Maria",
                email="duplicado@exemplo.com",
                senha="OutraSenha123!",
                telefone="(82) 98888-2222",
                endereco_dados=self.endereco_valido,
            )

    def test_cadastro_doador_pj_cnpj_invalido(self):
        with self.assertRaises(CnpjInvalido):
            UsuarioService.cadastrar_doador_pj(
                razao_social="Empresa Teste",
                cnpj="11.222.333/0001-00",  # dígitos verificadores inválidos
                email="empresa@exemplo.com",
                senha="SenhaForte123!",
                telefone="(82) 3333-4444",
                endereco_dados=self.endereco_valido,
            )

    def test_cadastro_doador_pj_cnpj_duplicado(self):
        UsuarioService.cadastrar_doador_pj(
            razao_social="Empresa Alpha",
            cnpj=self.cnpj_valido,
            email="alpha@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 3333-4444",
            endereco_dados=self.endereco_valido,
        )
        with self.assertRaises(CnpjJaCadastrado):
            UsuarioService.cadastrar_doador_pj(
                razao_social="Empresa Beta",
                cnpj=self.cnpj_valido,
                email="beta@exemplo.com",
                senha="SenhaForte123!",
                telefone="(82) 3333-5555",
                endereco_dados=self.endereco_valido,
            )

    def test_cadastro_endereco_incompleto(self):
        endereco_incompleto = dict(self.endereco_valido)
        endereco_incompleto["numero"] = ""
        with self.assertRaises(EnderecoInvalido):
            UsuarioService.cadastrar_doador_pf(
                nome="João Santos",
                email="joao@exemplo.com",
                senha="SenhaForte123!",
                telefone="(82) 99999-3333",
                endereco_dados=endereco_incompleto,
            )

    def test_inativar_e_anonimizar_pf(self):
        user = UsuarioService.cadastrar_doador_pf(
            nome="Carlos Oliveira",
            email="carlos@exemplo.com",
            senha="SenhaForte123!",
            telefone="(82) 99999-4444",
            endereco_dados=self.endereco_valido,
        )
        UsuarioService.inativar_e_anonimizar_pf(user.id, solicitante=user)

        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertTrue(user.is_anonimizado)
        self.assertEqual(user.first_name, "Doador Anonimizado")
        self.assertNotEqual(user.email, "carlos@exemplo.com")
        self.assertFalse(user.has_usable_password())


class ContasViewsTestCase(TestCase):
    def setUp(self):
        self.endereco_valido = {
            "cep": "57000-000",
            "logradouro": "Rua das Flores",
            "numero": "123",
            "complemento": "Apto 101",
            "bairro": "Centro",
            "municipio": "Maceió",
            "estado": "AL",
        }
        self.user_pf = UsuarioService.cadastrar_doador_pf(
            nome="Ana Lima",
            email="ana@exemplo.com",
            senha="SenhaValida123!",
            telefone="(82) 99999-5555",
            endereco_dados=self.endereco_valido,
        )

    def test_login_sucesso(self):
        response = self.client.post(
            reverse("contas:login"),
            {"email": "ana@exemplo.com", "senha": "SenhaValida123!"},
        )
        self.assertRedirects(response, reverse("painel:inicio"))

    def test_login_com_next_valido(self):
        response = self.client.post(
            reverse("contas:login"),
            {"email": "ana@exemplo.com", "senha": "SenhaValida123!", "next": "/solicitacoes/"},
        )
        self.assertRedirects(response, "/solicitacoes/")

    def test_login_com_next_invalido_ou_externo(self):
        response = self.client.post(
            reverse("contas:login"),
            {"email": "ana@exemplo.com", "senha": "SenhaValida123!", "next": "http://externo.com/malicioso"},
        )
        self.assertRedirects(response, reverse("painel:inicio"))

    def test_login_usuario_ja_autenticado_redireciona(self):
        self.client.login(username="ana@exemplo.com", password="SenhaValida123!")
        response = self.client.get(reverse("contas:login"))
        self.assertRedirects(response, reverse("painel:inicio"))

    def test_autenticar_e_obter_redirecionamento_retorna_painel(self):
        url_name = UsuarioService.autenticar_e_obter_redirecionamento(self.user_pf)
        self.assertEqual(url_name, "painel:inicio")

    def test_login_senha_incorreta(self):
        response = self.client.post(
            reverse("contas:login"),
            {"email": "ana@exemplo.com", "senha": "SenhaIncorreta!"},
        )
        self.assertEqual(response.status_code, 401)
        self.assertContains(response, "E-mail ou senha incorretos.", status_code=401)

    def test_logout_get_nao_permitido(self):
        self.client.login(username="ana@exemplo.com", password="SenhaValida123!")
        response = self.client.get(reverse("contas:logout"))
        self.assertEqual(response.status_code, 405)

    def test_logout_post_sucesso(self):
        self.client.login(username="ana@exemplo.com", password="SenhaValida123!")
        response = self.client.post(reverse("contas:logout"))
        self.assertRedirects(response, reverse("contas:login"))

    def test_inativar_conta_via_view(self):
        self.client.login(username="ana@exemplo.com", password="SenhaValida123!")
        response = self.client.post(reverse("contas:inativar"))
        self.assertRedirects(response, reverse("contas:login"))

        self.user_pf.refresh_from_db()
        self.assertFalse(self.user_pf.is_active)
        self.assertTrue(self.user_pf.is_anonimizado)
