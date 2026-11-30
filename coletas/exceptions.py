class ColetaDomainException(Exception):
    """Exceção base para o app de coletas."""


class SolicitacaoNaoDisponivel(ColetaDomainException):
    """Lançada quando a solicitação não está apta para atendimento/aceite."""


class SolicitacaoInvalidaParaRota(ColetaDomainException):
    """Lançada quando a solicitação não atende aos critérios para inclusão na rota."""


class RotaNaoEncontrada(ColetaDomainException):
    """Lançada quando a rota não existe ou não pertence à cooperativa."""


class JustificativaObrigatoria(ColetaDomainException):
    """Lançada quando equipamentos não foram recolhidos e falta justificativa."""


class ComprovanteNaoEncontrado(ColetaDomainException):
    """Lançada quando o comprovante não existe."""


class AcessoNegado(ColetaDomainException):
    """Lançada quando o usuário não tem permissão para acessar a ação ou o comprovante."""


class DadosInvalidos(ColetaDomainException):
    """Lançada quando parâmetros da coleta são inválidos."""
