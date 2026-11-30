from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from contas.models import Endereco, PerfilCooperativa


class StatusSolicitacao(models.TextChoices):
    RASCUNHO = "RASCUNHO", "Rascunho"
    AGENDADA = "AGENDADA", "Agendada / Aberta"
    ACEITA = "ACEITA", "Aceita por Cooperativa"
    COLETADA = "COLETADA", "Coletada"
    CANCELADA = "CANCELADA", "Cancelada"


class PeriodoColeta(models.TextChoices):
    MANHA = "MANHA", "Manhã (08h às 12h)"
    TARDE = "TARDE", "Tarde (13h às 18h)"
    INTEGRAL = "INTEGRAL", "Horário Comercial"


class TipoEquipamento(models.TextChoices):
    CELULAR = "celular", "Celular / Smartphone"
    COMPUTADOR = "computador", "Computador / Notebook"
    TELEVISAO = "televisao", "Televisão / Monitor"
    ELETRODOMESTICO = "eletrodomestico", "Eletrodoméstico"
    CABO = "cabo", "Cabos e Fios"
    BATERIA = "bateria", "Bateria / Pilhas"


class StatusEquipamento(models.TextChoices):
    SOLICITADO = "SOLICITADO", "Solicitado"
    RECOLHIDO = "RECOLHIDO", "Recolhido"
    NAO_RECOLHIDO = "NAO_RECOLHIDO", "Não Recolhido"
    AVALIADO = "AVALIADO", "Avaliado"
    DESTINADO = "DESTINADO", "Destinado"
    FINALIZADO = "FINALIZADO", "Finalizado"


class SolicitacaoDescarte(models.Model):
    doador = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="solicitacoes",
    )
    status = models.CharField(
        max_length=20,
        choices=StatusSolicitacao.choices,
        default=StatusSolicitacao.RASCUNHO,
    )
    data_solicitacao = models.DateField(default=timezone.localdate)
    data_agendamento = models.DateField(null=True, blank=True)
    periodo_agendamento = models.CharField(
        max_length=20,
        choices=PeriodoColeta.choices,
        blank=True,
    )
    cooperativa_escolhida = models.ForeignKey(
        PerfilCooperativa,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="solicitacoes_direcionadas",
    )
    endereco_coleta = models.ForeignKey(
        Endereco,
        on_delete=models.PROTECT,
        related_name="solicitacoes_coleta",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["doador", "status"]),
            models.Index(fields=["status"]),
            models.Index(fields=["data_agendamento"]),
        ]
        ordering = ["-data_solicitacao", "-id"]

    def __str__(self) -> str:
        return f"Solicitação #{self.id} - {self.get_status_display()}"


class Equipamento(models.Model):
    solicitacao = models.ForeignKey(
        SolicitacaoDescarte,
        on_delete=models.CASCADE,
        related_name="equipamentos",
    )
    tipo = models.CharField(max_length=30, choices=TipoEquipamento.choices)
    marca = models.CharField(max_length=100, blank=True)
    modelo = models.CharField(max_length=100, blank=True)
    estado_conservacao = models.CharField(max_length=100, blank=True)
    peso_estimado = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
    )
    tempo_uso_anos = models.PositiveIntegerField(null=True, blank=True)
    exige_cuidado_especial = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=StatusEquipamento.choices,
        default=StatusEquipamento.SOLICITADO,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(peso_estimado__isnull=False) | Q(tempo_uso_anos__isnull=False),
                name="peso_ou_tempo_uso_obrigatorio",
            )
        ]

    def __str__(self) -> str:
        return f"Equipamento #{self.id}: {self.get_tipo_display()} ({self.marca} {self.modelo})"
