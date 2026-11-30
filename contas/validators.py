import re


def validar_cnpj(cnpj: str) -> bool:
    """Valida o número de CNPJ pelos dígitos verificadores."""
    numeros = re.sub(r"\D", "", str(cnpj or ""))
    if len(numeros) != 14:
        return False
    if len(set(numeros)) == 1:
        return False

    pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_1 = sum(int(digito) * peso for digito, peso in zip(numeros[:12], pesos_1))
    resto_1 = soma_1 % 11
    digito_1 = 0 if resto_1 < 2 else 11 - resto_1

    if int(numeros[12]) != digito_1:
        return False

    pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_2 = sum(int(digito) * peso for digito, peso in zip(numeros[:13], pesos_2))
    resto_2 = soma_2 % 11
    digito_2 = 0 if resto_2 < 2 else 11 - resto_2

    return int(numeros[13]) == digito_2


def formatar_cnpj(cnpj: str) -> str:
    """Retorna o CNPJ formatado no padrão XX.XXX.XXX/XXXX-XX."""
    numeros = re.sub(r"\D", "", str(cnpj or ""))
    if len(numeros) != 14:
        return cnpj
    return f"{numeros[:2]}.{numeros[2:5]}.{numeros[5:8]}/{numeros[8:12]}-{numeros[12:]}"
