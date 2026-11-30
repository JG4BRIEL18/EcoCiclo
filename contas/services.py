from typing import Any
from django.contrib.auth import get_user_model
from django.db import transaction

from contas.exceptions import (
    AcessoNegado,
    CnpjInvalido,
    CnpjJaCadastrado,
    DadosInvalidos,
    EmailJaCadastrado,
    EnderecoInvalido,
    UsuarioNaoEncontrado,
)
from contas.models import (
    Endereco,
    PerfilCooperativa,
    PerfilDoadorPF,
    PerfilDoadorPJ,
    TipoUsuario,
    Usuario,
)
from contas.validators import formatar_cnpj, validar_cnpj


class UsuarioService:
    @staticmethod
    def _validar_endereco(dados: dict[str, Any]) -> None:
        campos_obrigatorios = ["cep", "logradouro", "numero", "bairro", "municipio", "estado"]
        for campo in campos_obrigatorios:
            valor = str(dados.get(campo) or "").strip()
            if not valor:
                raise EnderecoInvalido(f"O campo de endereço '{campo}' é obrigatório.")

    @classmethod
    def cadastrar_doador_pf(
        cls,
        nome: str,
        email: str,
        senha: str,
        telefone: str,
        endereco_dados: dict[str, Any],
    ) -> Usuario:
        email = (email or "").strip().lower()
        if not email or not senha:
            raise DadosInvalidos("E-mail e senha são obrigatórios.")

        if Usuario.objects.filter(email=email).exists():
            raise EmailJaCadastrado("Este e-mail já está cadastrado no sistema.")

        cls._validar_endereco(endereco_dados)

        with transaction.atomic():
            endereco = Endereco.objects.create(
                cep=endereco_dados.get("cep", "").strip(),
                logradouro=endereco_dados.get("logradouro", "").strip(),
                numero=endereco_dados.get("numero", "").strip(),
                complemento=endereco_dados.get("complemento", "").strip(),
                bairro=endereco_dados.get("bairro", "").strip(),
                municipio=endereco_dados.get("municipio", "").strip(),
                estado=endereco_dados.get("estado", "").strip().upper(),
            )

            usuario = Usuario.objects.create_user(
                username=email,
                email=email,
                password=senha,
                first_name=nome.strip(),
                telefone=telefone.strip(),
                tipo=TipoUsuario.DOADOR_PF,
            )

            PerfilDoadorPF.objects.create(
                usuario=usuario,
                endereco=endereco,
            )

        return usuario

    @classmethod
    def cadastrar_doador_pj(
        cls,
        razao_social: str,
        cnpj: str,
        email: str,
        senha: str,
        telefone: str,
        endereco_dados: dict[str, Any],
    ) -> Usuario:
        email = (email or "").strip().lower()
        if not email or not senha or not razao_social:
            raise DadosInvalidos("Razão social, e-mail e senha são obrigatórios.")

        if not validar_cnpj(cnpj):
            raise CnpjInvalido("O CNPJ informado possui dígitos verificadores inválidos.")

        cnpj_formatado = formatar_cnpj(cnpj)

        if (
            PerfilDoadorPJ.objects.filter(cnpj=cnpj_formatado).exists()
            or PerfilCooperativa.objects.filter(cnpj=cnpj_formatado).exists()
        ):
            raise CnpjJaCadastrado("Este CNPJ já está cadastrado no sistema.")

        if Usuario.objects.filter(email=email).exists():
            raise EmailJaCadastrado("Este e-mail já está cadastrado no sistema.")

        cls._validar_endereco(endereco_dados)

        with transaction.atomic():
            endereco = Endereco.objects.create(
                cep=endereco_dados.get("cep", "").strip(),
                logradouro=endereco_dados.get("logradouro", "").strip(),
                numero=endereco_dados.get("numero", "").strip(),
                complemento=endereco_dados.get("complemento", "").strip(),
                bairro=endereco_dados.get("bairro", "").strip(),
                municipio=endereco_dados.get("municipio", "").strip(),
                estado=endereco_dados.get("estado", "").strip().upper(),
            )

            usuario = Usuario.objects.create_user(
                username=email,
                email=email,
                password=senha,
                telefone=telefone.strip(),
                tipo=TipoUsuario.DOADOR_PJ,
            )

            PerfilDoadorPJ.objects.create(
                usuario=usuario,
                razao_social=razao_social.strip(),
                cnpj=cnpj_formatado,
                endereco=endereco,
            )

        return usuario

    @classmethod
    def cadastrar_cooperativa(
        cls,
        razao_social: str,
        cnpj: str,
        email: str,
        senha: str,
        telefone: str,
        horario_atendimento: str,
        tipos_aceitos: list[str],
        endereco_dados: dict[str, Any],
        latitude: Any = None,
        longitude: Any = None,
    ) -> Usuario:
        email = (email or "").strip().lower()
        if not email or not senha or not razao_social:
            raise DadosInvalidos("Razão social, e-mail e senha são obrigatórios.")

        if not validar_cnpj(cnpj):
            raise CnpjInvalido("O CNPJ informado possui dígitos verificadores inválidos.")

        cnpj_formatado = formatar_cnpj(cnpj)

        if (
            PerfilCooperativa.objects.filter(cnpj=cnpj_formatado).exists()
            or PerfilDoadorPJ.objects.filter(cnpj=cnpj_formatado).exists()
        ):
            raise CnpjJaCadastrado("Este CNPJ já está cadastrado no sistema.")

        if Usuario.objects.filter(email=email).exists():
            raise EmailJaCadastrado("Este e-mail já está cadastrado no sistema.")

        cls._validar_endereco(endereco_dados)

        with transaction.atomic():
            endereco = Endereco.objects.create(
                cep=endereco_dados.get("cep", "").strip(),
                logradouro=endereco_dados.get("logradouro", "").strip(),
                numero=endereco_dados.get("numero", "").strip(),
                complemento=endereco_dados.get("complemento", "").strip(),
                bairro=endereco_dados.get("bairro", "").strip(),
                municipio=endereco_dados.get("municipio", "").strip(),
                estado=endereco_dados.get("estado", "").strip().upper(),
                latitude=latitude,
                longitude=longitude,
            )

            usuario = Usuario.objects.create_user(
                username=email,
                email=email,
                password=senha,
                telefone=telefone.strip(),
                tipo=TipoUsuario.COOPERATIVA,
            )

            PerfilCooperativa.objects.create(
                usuario=usuario,
                razao_social=razao_social.strip(),
                cnpj=cnpj_formatado,
                horario_atendimento=(horario_atendimento or "").strip(),
                tipos_equipamento_aceitos=list(tipos_aceitos or []),
                endereco=endereco,
            )

        return usuario

    @staticmethod
    def autenticar_e_obter_redirecionamento(usuario: Usuario) -> str:
        if not usuario.is_active:
            raise AcessoNegado("Esta conta está inativa ou foi anonimizada.")

        return "painel:inicio"

    @classmethod
    def inativar_e_anonimizar_pf(cls, usuario_id: int, solicitante: Usuario) -> None:
        try:
            usuario = Usuario.objects.select_related("perfil_doador_pf__endereco").get(pk=usuario_id)
        except Usuario.DoesNotExist as exc:
            raise UsuarioNaoEncontrado("Usuário não encontrado.") from exc

        if solicitante.id != usuario.id and not solicitante.is_superuser:
            raise AcessoNegado("Você não tem permissão para inativar esta conta.")

        with transaction.atomic():
            usuario.is_active = False
            usuario.is_anonimizado = True
            usuario.first_name = "Doador Anonimizado"
            usuario.last_name = f"#{usuario.id}"
            usuario.email = f"anonimizado_{usuario.id}@ecociclo.local"
            usuario.username = f"anonimizado_{usuario.id}"
            usuario.telefone = "(00)00000-0000"
            usuario.set_unusable_password()
            usuario.save(
                update_fields=[
                    "is_active",
                    "is_anonimizado",
                    "first_name",
                    "last_name",
                    "email",
                    "username",
                    "telefone",
                    "password",
                ]
            )

    @classmethod
    def atualizar_perfil(cls, usuario: Usuario, dados: dict[str, Any]) -> None:
        with transaction.atomic():
            if "telefone" in dados:
                usuario.telefone = dados["telefone"].strip()
                usuario.save(update_fields=["telefone"])

            endereco = None
            if hasattr(usuario, "perfil_doador_pf"):
                endereco = usuario.perfil_doador_pf.endereco
            elif hasattr(usuario, "perfil_doador_pj"):
                endereco = usuario.perfil_doador_pj.endereco
                if "razao_social" in dados:
                    usuario.perfil_doador_pj.razao_social = dados["razao_social"].strip()
                    usuario.perfil_doador_pj.save(update_fields=["razao_social"])
            elif hasattr(usuario, "perfil_cooperativa"):
                coop = usuario.perfil_cooperativa
                endereco = coop.endereco
                if "horario_atendimento" in dados:
                    coop.horario_atendimento = dados["horario_atendimento"].strip()
                if "tipos_equipamento_aceitos" in dados:
                    coop.tipos_equipamento_aceitos = dados["tipos_equipamento_aceitos"]
                coop.save()

            if endereco and "endereco" in dados:
                cls._validar_endereco(dados["endereco"])
                end_data = dados["endereco"]
                endereco.cep = end_data.get("cep", endereco.cep).strip()
                endereco.logradouro = end_data.get("logradouro", endereco.logradouro).strip()
                endereco.numero = end_data.get("numero", endereco.numero).strip()
                endereco.complemento = end_data.get("complemento", endereco.complemento).strip()
                endereco.bairro = end_data.get("bairro", endereco.bairro).strip()
                endereco.municipio = end_data.get("municipio", endereco.municipio).strip()
                endereco.estado = end_data.get("estado", endereco.estado).strip().upper()
                if "latitude" in end_data:
                    endereco.latitude = end_data["latitude"]
                if "longitude" in end_data:
                    endereco.longitude = end_data["longitude"]
                endereco.save()
