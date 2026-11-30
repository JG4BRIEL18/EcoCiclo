from django import forms
from django.utils import timezone

from solicitacoes.models import SolicitacaoDescarte


class RotaCreateForm(forms.Form):
    data_rota = forms.DateField(
        label="Data da Rota",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    coletor_responsavel = forms.CharField(
        max_length=150,
        label="Coletor Responsável / Motorista",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Nome do coletor"}),
    )
    solicitacoes = forms.ModelMultipleChoiceField(
        queryset=SolicitacaoDescarte.objects.none(),
        label="Solicitações Aceitas para Esta Data",
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, cooperativa=None, data_rota=None, **kwargs):
        super().__init__(*args, **kwargs)
        if cooperativa and data_rota:
            self.fields["solicitacoes"].queryset = SolicitacaoDescarte.objects.filter(
                atendimento__cooperativa=cooperativa,
                data_agendamento=data_rota,
            )


class ConfirmacaoColetaForm(forms.Form):
    data_hora_coleta = forms.DateTimeField(
        label="Data e Hora Efetiva da Coleta",
        widget=forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
    )
    coletor_responsavel = forms.CharField(
        max_length=150,
        label="Coletor Executor",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    observacoes = forms.CharField(
        required=False,
        label="Observações / Justificativa de Itens Ausentes",
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Descreva o motivo caso algum equipamento não tenha sido entregue..."}),
    )
