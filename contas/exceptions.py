class ContasDomainException(Exception):
    """Exceção base de domínio para o app de contas."""


class EmailJaCadastrado(ContasDomainException):
    """Lançada quando se tenta cadastrar um e-mail já existente."""


class CnpjJaCadastrado(ContasDomainException):
    """Lançada quando se tenta cadastrar um CNPJ já existente."""


class CnpjInvalido(ContasDomainException):
    """Lançada quando os dígitos do CNPJ não atendem ao algoritmo verificador."""


class EnderecoInvalido(ContasDomainException):
    """Lançada quando dados obrigatórios de endereço estão ausentes."""


class AcessoNegado(ContasDomainException):
    """Lançada quando o usuário tenta executar ação não permitida para seu perfil."""


class UsuarioNaoEncontrado(ContasDomainException):
    """Lançada quando o usuário solicitado não existe."""


class DadosInvalidos(ContasDomainException):
    """Lançada quando campos essenciais contêm valores inválidos."""
