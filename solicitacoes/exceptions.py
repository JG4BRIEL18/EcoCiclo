class SolicitacaoDomainException(Exception):
    """Exceção base para o app de solicitações."""


class SolicitacaoNaoEncontrada(SolicitacaoDomainException):
    """Lançada quando a solicitação não é encontrada."""


class EquipamentoNaoEncontrado(SolicitacaoDomainException):
    """Lançada quando um equipamento específico não é encontrado."""


class SolicitacaoSemEquipamentos(SolicitacaoDomainException):
    """Lançada quando se tenta agendar uma solicitação sem itens."""


class SolicitacaoBloqueada(SolicitacaoDomainException):
    """Lançada quando uma solicitação não pode mais ser alterada."""


class DataInvalida(SolicitacaoDomainException):
    """Lançada quando a data é anterior ao dia atual."""


class CooperativaIncompativel(SolicitacaoDomainException):
    """Lançada quando a cooperativa escolhida não aceita os tipos da solicitação."""


class OperacaoNaoPermitida(SolicitacaoDomainException):
    """Lançada quando o status da solicitação impede a operação."""


class DadosInvalidos(SolicitacaoDomainException):
    """Lançada quando campos essenciais contêm dados inválidos."""
