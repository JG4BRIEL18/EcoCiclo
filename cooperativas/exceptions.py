class CooperativaDomainException(Exception):
    """Exceção base para o app de cooperativas."""


class CooperativaNaoEncontrada(CooperativaDomainException):
    """Lançada quando uma cooperativa requisitada não é localizada."""


class CoordenadasInvalidas(CooperativaDomainException):
    """Lançada quando latitude ou longitude ultrapassam limites geográficos."""


class ParametroInvalido(CooperativaDomainException):
    """Lançada quando parâmetros de busca são inválidos."""
