from django import forms

from contas.models import PerfilCooperativa
from solicitacoes.models import PeriodoColeta, StatusSolicitacao, TipoEquipamento


class EquipamentoForm(forms.Form):
    tipo = forms.ChoiceField(
        choices=TipoEquipamento.choices,
        label="Tipo de Equipamento",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    marca = forms.CharField(
        max_length=100,
        required=False,
        label="Marca",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Samsung, Dell, LG"}),
    )
    modelo = forms.CharField(
        max_length=100,
        required=False,
        label="Modelo",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Inspiron 15, Galaxy S20"}),
    )
    estado_conservacao = forms.CharField(
        max_length=100,
        required=False,
        label="Estado de Conservação / Condição",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Bom estado, Não liga, Tela trincada"}),
    )
    peso_estimado = forms.DecimalField(
        required=False,
        max_digits=7,
        decimal_places=2,
        label="Estimativa de Peso (kg)",
        widget=forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "placeholder": "Ex: 2.5"}),
    )
    tempo_uso_anos = forms.IntegerField(
        required=False,
        min_value=0,
        label="Tempo de Uso (anos)",
        widget=forms.NumberInput(attrs={"class": "form-control", "placeholder": "Ex: 3"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        peso = cleaned_data.get("peso_estimado")
        tempo = cleaned_data.get("tempo_uso_anos")

        if peso is None and tempo is None:
            raise forms.ValidationError(
                "Informe ao menos um parâmetro: Estimativa de Peso (kg) OU Tempo de Uso (anos)."
            )
        return cleaned_data


class AgendamentoForm(forms.Form):
    data_agendamento = forms.DateField(
        label="Data Desejada para Coleta",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    periodo_agendamento = forms.ChoiceField(
        choices=PeriodoColeta.choices,
        label="Período do Dia",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    cooperativa_escolhida = forms.ModelChoiceField(
        queryset=PerfilCooperativa.objects.filter(usuario__is_active=True),
        required=False,
        label="Cooperativa de Preferência (Opcional)",
        empty_label="Qualquer cooperativa disponível na região",
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class ReagendamentoForm(forms.Form):
    nova_data = forms.DateField(
        label="Nova Data",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    novo_periodo = forms.ChoiceField(
        choices=PeriodoColeta.choices,
        label="Novo Período",
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class SolicitacaoFiltroForm(forms.Form):
    codigo = forms.IntegerField(
        required=False,
        label="Código da Solicitação",
        widget=forms.NumberInput(attrs={"class": "form-control", "placeholder": "#"}),
    )
    status = forms.ChoiceField(
        choices=[("", "Todos os status")] + StatusSolicitacao.choices,
        required=False,
        label="Status",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    tipo_equipamento = forms.ChoiceField(
        choices=[("", "Todos os tipos")] + TipoEquipamento.choices,
        required=False,
        label="Tipo de Eletrônico",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    data_inicio = forms.DateField(
        required=False,
        label="Data Inicial",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    data_fim = forms.DateField(
        required=False,
        label="Data Final",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )

    def get_filtros(self) -> dict:
        return {k: v for k, v in self.cleaned_data.items() if v not in (None, "")}
