from django import forms

from contas.forms import TIPOS_EQUIPAMENTO_CHOICES


class CooperativaBuscaForm(forms.Form):
    municipio = forms.CharField(
        required=False,
        label="Município",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Maceió"}),
    )
    bairro = forms.CharField(
        required=False,
        label="Bairro",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Centro"}),
    )
    cep = forms.CharField(
        required=False,
        label="CEP",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "00000-000"}),
    )
    tipo_equipamento = forms.ChoiceField(
        choices=[("", "Todos os tipos")] + TIPOS_EQUIPAMENTO_CHOICES,
        required=False,
        label="Tipo de Eletrônico Aceito",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    latitude_origem = forms.DecimalField(
        required=False,
        widget=forms.HiddenInput(),
        max_digits=9,
        decimal_places=6,
    )
    longitude_origem = forms.DecimalField(
        required=False,
        widget=forms.HiddenInput(),
        max_digits=9,
        decimal_places=6,
    )

    def get_filtros(self) -> dict:
        return {
            "municipio": self.cleaned_data.get("municipio"),
            "bairro": self.cleaned_data.get("bairro"),
            "cep": self.cleaned_data.get("cep"),
            "tipo_equipamento": self.cleaned_data.get("tipo_equipamento"),
        }
