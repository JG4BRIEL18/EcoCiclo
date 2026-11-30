from django.db import models
from django.utils import timezone

from contas.models import PerfilCooperativa
from solicitacoes.models import SolicitacaoDescarte


class StatusRota(models.TextChoices):
    EM_ANDAMENTO = "EM_ANDAMENTO", "Em Andamento"
    CONCLUIDA = "CONCLUIDA", "Concluída"


class AtendimentoSolicitacao(models.Model):
    solicitacao = models.OneToOneField(
        SolicitacaoDescarte,
        on_delete=models.CASCADE,
        related_name="atendimento",
    )
    cooperativa = models.ForeignKey(
        PerfilCooperativa,
        on_delete=models.PROTECT,
        related_name="atendimentos",
    )
    data_aceite = models.DateTimeField(default=timezone.now)

    def __str__(self) -> str:
        return f"Atendimento da Solicitação #{self.solicitacao_id} por {self.cooperativa.razao_social}"


class RotaColeta(models.Model):
    cooperativa = models.ForeignKey(
        PerfilCooperativa,
        on_delete=models.PROTECT,
        related_name="rotas",
    )
    data_rota = models.DateField()
    coletor_responsavel = models.CharField(max_length=150)
    alerta_itens_perigosos = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=StatusRota.choices,
        default=StatusRota.EM_ANDAMENTO,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_rota", "-id"]

    def __str__(self) -> str:
        return f"Rota {self.data_rota} - {self.coletor_responsavel} ({self.get_status_display()})"


class ItemRota(models.Model):
    rota = models.ForeignKey(
        RotaColeta,
        related_name="paradas",
        on_delete=models.CASCADE,
    )
    solicitacao = models.ForeignKey(
        SolicitacaoDescarte,
        on_delete=models.PROTECT,
        related_name="itens_rota",
    )
    ordem = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["rota", "solicitacao"], name="solicitacao_unica_por_rota"),
            models.UniqueConstraint(fields=["rota", "ordem"], name="ordem_unica_por_rota"),
        ]
        ordering = ["ordem"]

    def __str__(self) -> str:
        return f"Parada #{self.ordem} - Solicitação #{self.solicitacao_id}"


class ConfirmacaoColeta(models.Model):
    solicitacao = models.OneToOneField(
        SolicitacaoDescarte,
        on_delete=models.PROTECT,
        related_name="confirmacao_coleta",
    )
    cooperativa = models.ForeignKey(
        PerfilCooperativa,
        on_delete=models.PROTECT,
        related_name="coletas_confirmadas",
    )
    data_hora_coleta = models.DateTimeField()
    coletor_responsavel = models.CharField(max_length=150)
    observacoes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Coleta Solicitação #{self.solicitacao_id} em {self.data_hora_coleta}"


class ComprovanteColeta(models.Model):
    confirmacao = models.OneToOneField(
        ConfirmacaoColeta,
        on_delete=models.PROTECT,
        related_name="comprovante",
    )
    numero_comprovante = models.CharField(max_length=32, unique=True)
    data_emissao = models.DateTimeField(default=timezone.now)
    dados_congelados = models.JSONField(default=dict)

    def __str__(self) -> str:
        return f"Comprovante {self.numero_comprovante}"
