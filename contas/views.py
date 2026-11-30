from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from contas.exceptions import (
    AcessoNegado,
    CnpjInvalido,
    CnpjJaCadastrado,
    DadosInvalidos,
    EmailJaCadastrado,
    EnderecoInvalido,
    UsuarioNaoEncontrado,
)
from contas.forms import (
    CooperativaRegistroForm,
    DoadorPFRegistroForm,
    DoadorPJRegistroForm,
    LoginForm,
    PerfilUpdateForm,
)
from contas.models import TipoUsuario
from contas.services import UsuarioService


class LoginView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        if request.user.is_authenticated:
            return redirect("painel:inicio")
        next_url = request.GET.get("next", "")
        form = LoginForm()
        return render(request, "contas/login.html", {"form": form, "next": next_url})

    def post(self, request: HttpRequest) -> HttpResponse:
        next_url = request.POST.get("next") or request.GET.get("next", "")
        form = LoginForm(request.POST)
        if not form.is_valid():
            return render(request, "contas/login.html", {"form": form, "next": next_url}, status=400)

        email = form.cleaned_data["email"].strip().lower()
        senha = form.cleaned_data["senha"]

        user = authenticate(request, username=email, password=senha)
        if user is None:
            messages.error(request, "E-mail ou senha incorretos.")
            return render(request, "contas/login.html", {"form": form, "next": next_url}, status=401)

        if not user.is_active:
            messages.error(request, "Esta conta está inativa ou foi anonimizada.")
            return render(request, "contas/login.html", {"form": form, "next": next_url}, status=403)

        login(request, user)
        messages.success(request, f"Bem-vindo(a) de volta, {user.first_name or user.username}!")

        redirect_target = UsuarioService.autenticar_e_obter_redirecionamento(user)
        default_url = reverse(redirect_target)

        if next_url and url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect(default_url)


class LogoutView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest) -> HttpResponse:
        logout(request)
        messages.info(request, "Sessão encerrada com sucesso.")
        return redirect("contas:login")


class DoadorPFRegistroView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        form = DoadorPFRegistroForm()
        return render(request, "contas/cadastro_pf.html", {"form": form})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = DoadorPFRegistroForm(request.POST)
        if not form.is_valid():
            return render(request, "contas/cadastro_pf.html", {"form": form}, status=400)

        try:
            UsuarioService.cadastrar_doador_pf(
                nome=form.cleaned_data["nome"],
                email=form.cleaned_data["email"],
                senha=form.cleaned_data["senha"],
                telefone=form.cleaned_data["telefone"],
                endereco_dados=form.get_endereco_dados(),
            )
        except EmailJaCadastrado as exc:
            form.add_error("email", str(exc))
            return render(request, "contas/cadastro_pf.html", {"form": form}, status=400)
        except (EnderecoInvalido, DadosInvalidos) as exc:
            messages.error(request, str(exc))
            return render(request, "contas/cadastro_pf.html", {"form": form}, status=400)

        messages.success(request, "Cadastro realizado com sucesso! Faça seu login para continuar.")
        return redirect("contas:login")


class DoadorPJRegistroView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        form = DoadorPJRegistroForm()
        return render(request, "contas/cadastro_pj.html", {"form": form})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = DoadorPJRegistroForm(request.POST)
        if not form.is_valid():
            return render(request, "contas/cadastro_pj.html", {"form": form}, status=400)

        try:
            UsuarioService.cadastrar_doador_pj(
                razao_social=form.cleaned_data["razao_social"],
                cnpj=form.cleaned_data["cnpj"],
                email=form.cleaned_data["email"],
                senha=form.cleaned_data["senha"],
                telefone=form.cleaned_data["telefone"],
                endereco_dados=form.get_endereco_dados(),
            )
        except CnpjInvalido as exc:
            form.add_error("cnpj", str(exc))
            return render(request, "contas/cadastro_pj.html", {"form": form}, status=400)
        except CnpjJaCadastrado as exc:
            form.add_error("cnpj", str(exc))
            return render(request, "contas/cadastro_pj.html", {"form": form}, status=400)
        except EmailJaCadastrado as exc:
            form.add_error("email", str(exc))
            return render(request, "contas/cadastro_pj.html", {"form": form}, status=400)
        except (EnderecoInvalido, DadosInvalidos) as exc:
            messages.error(request, str(exc))
            return render(request, "contas/cadastro_pj.html", {"form": form}, status=400)

        messages.success(request, "Cadastro corporativo realizado com sucesso! Faça login para gerenciar coletas.")
        return redirect("contas:login")


class CooperativaRegistroView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        form = CooperativaRegistroForm()
        return render(request, "contas/cadastro_cooperativa.html", {"form": form})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = CooperativaRegistroForm(request.POST)
        if not form.is_valid():
            return render(request, "contas/cadastro_cooperativa.html", {"form": form}, status=400)

        try:
            UsuarioService.cadastrar_cooperativa(
                razao_social=form.cleaned_data["razao_social"],
                cnpj=form.cleaned_data["cnpj"],
                email=form.cleaned_data["email"],
                senha=form.cleaned_data["senha"],
                telefone=form.cleaned_data["telefone"],
                horario_atendimento=form.cleaned_data["horario_atendimento"],
                tipos_aceitos=form.cleaned_data["tipos_equipamento_aceitos"],
                endereco_dados=form.get_endereco_dados(),
            )
        except CnpjInvalido as exc:
            form.add_error("cnpj", str(exc))
            return render(request, "contas/cadastro_cooperativa.html", {"form": form}, status=400)
        except CnpjJaCadastrado as exc:
            form.add_error("cnpj", str(exc))
            return render(request, "contas/cadastro_cooperativa.html", {"form": form}, status=400)
        except EmailJaCadastrado as exc:
            form.add_error("email", str(exc))
            return render(request, "contas/cadastro_cooperativa.html", {"form": form}, status=400)
        except (EnderecoInvalido, DadosInvalidos) as exc:
            messages.error(request, str(exc))
            return render(request, "contas/cadastro_cooperativa.html", {"form": form}, status=400)

        messages.success(request, "Cadastro da cooperativa realizado! Acesse sua conta.")
        return redirect("contas:login")


class PerfilView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        user = request.user
        initial_data = {"telefone": user.telefone}

        endereco = None
        if hasattr(user, "perfil_doador_pf"):
            endereco = user.perfil_doador_pf.endereco
        elif hasattr(user, "perfil_doador_pj"):
            endereco = user.perfil_doador_pj.endereco
        elif hasattr(user, "perfil_cooperativa"):
            coop = user.perfil_cooperativa
            endereco = coop.endereco
            initial_data["horario_atendimento"] = coop.horario_atendimento
            initial_data["tipos_equipamento_aceitos"] = coop.tipos_equipamento_aceitos

        if endereco:
            initial_data.update(
                {
                    "cep": endereco.cep,
                    "logradouro": endereco.logradouro,
                    "numero": endereco.numero,
                    "complemento": endereco.complemento,
                    "bairro": endereco.bairro,
                    "municipio": endereco.municipio,
                    "estado": endereco.estado,
                }
            )

        form = PerfilUpdateForm(initial=initial_data)
        return render(request, "contas/perfil.html", {"form": form, "usuario": user})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = PerfilUpdateForm(request.POST)
        if not form.is_valid():
            return render(request, "contas/perfil.html", {"form": form, "usuario": request.user}, status=400)

        dados = {
            "telefone": form.cleaned_data["telefone"],
            "endereco": form.get_endereco_dados(),
        }
        if request.user.tipo == TipoUsuario.COOPERATIVA:
            dados["horario_atendimento"] = form.cleaned_data.get("horario_atendimento", "")
            dados["tipos_equipamento_aceitos"] = form.cleaned_data.get("tipos_equipamento_aceitos", [])

        try:
            UsuarioService.atualizar_perfil(request.user, dados)
        except EnderecoInvalido as exc:
            messages.error(request, str(exc))
            return render(request, "contas/perfil.html", {"form": form, "usuario": request.user}, status=400)

        messages.success(request, "Dados cadastrais atualizados com sucesso!")
        return redirect("contas:perfil")


class InativarContaView(LoginRequiredMixin, View):
    def post(self, request: HttpRequest) -> HttpResponse:
        if request.user.tipo != TipoUsuario.DOADOR_PF:
            messages.error(request, "Apenas doadores pessoa física podem solicitar a anonimização automática direta.")
            return redirect("contas:perfil")

        try:
            UsuarioService.inativar_e_anonimizar_pf(usuario_id=request.user.id, solicitante=request.user)
        except (UsuarioNaoEncontrado, AcessoNegado) as exc:
            messages.error(request, str(exc))
            return redirect("contas:perfil")

        logout(request)
        messages.info(request, "Sua conta foi inativada e seus dados pessoais foram anonimizados conforme a LGPD.")
        return redirect("contas:login")
