from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class TipoUsuario(models.TextChoices):
    DOADOR_PF = "DOADOR_PF", "Doador Pessoa Física"
    DOADOR_PJ = "DOADOR_PJ", "Doador Pessoa Jurídica"
    COOPERATIVA = "COOPERATIVA", "Cooperativa / Coletor"


class Usuario(AbstractUser):
    tipo = models.CharField(
        max_length=20,
        choices=TipoUsuario.choices,
        default=TipoUsuario.DOADOR_PF,
    )
    telefone = models.CharField(max_length=20, blank=True)
    is_anonimizado = models.BooleanField(default=False)
    email = models.EmailField(unique=True)

    class Meta:
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["tipo"]),
        ]

    def __str__(self) -> str:
        return f"{self.username} ({self.get_tipo_display()})"


class Endereco(models.Model):
    cep = models.CharField(max_length=9)
    logradouro = models.CharField(max_length=255)
    numero = models.CharField(max_length=20)
    complemento = models.CharField(max_length=100, blank=True)
    bairro = models.CharField(max_length=100)
    municipio = models.CharField(max_length=100)
    estado = models.CharField(max_length=2)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.logradouro}, {self.numero} - {self.bairro}, {self.municipio}/{self.estado}"


class PerfilDoadorPF(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil_doador_pf",
    )
    endereco = models.OneToOneField(
        Endereco,
        on_delete=models.PROTECT,
        related_name="perfil_doador_pf",
    )

    def __str__(self) -> str:
        return f"Perfil PF: {self.usuario.get_full_name() or self.usuario.username}"


class PerfilDoadorPJ(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil_doador_pj",
    )
    razao_social = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18, unique=True)
    endereco = models.OneToOneField(
        Endereco,
        on_delete=models.PROTECT,
        related_name="perfil_doador_pj",
    )

    def __str__(self) -> str:
        return f"Perfil PJ: {self.razao_social} ({self.cnpj})"


class PerfilCooperativa(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil_cooperativa",
    )
    razao_social = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18, unique=True)
    horario_atendimento = models.CharField(max_length=100)
    tipos_equipamento_aceitos = models.JSONField(default=list)
    endereco = models.OneToOneField(
        Endereco,
        on_delete=models.PROTECT,
        related_name="perfil_cooperativa",
    )

    def __str__(self) -> str:
        return f"Cooperativa: {self.razao_social} ({self.cnpj})"
