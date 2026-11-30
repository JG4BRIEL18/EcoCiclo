from django import forms

TIPOS_EQUIPAMENTO_CHOICES = [
    ("celular", "Celular / Smartphone"),
    ("computador", "Computador / Notebook"),
    ("televisao", "Televisão / Monitor"),
    ("eletrodomestico", "Eletrodoméstico"),
    ("cabo", "Cabos e Fios"),
    ("bateria", "Baterias e Pilhas"),
]

ESTADOS_CHOICES = [
    ("", "Selecione"),
    ("AC", "Acre"), ("AL", "Alagoas"), ("AP", "Amapá"), ("AM", "Amazonas"),
    ("BA", "Bahia"), ("CE", "Ceará"), ("DF", "Distrito Federal"), ("ES", "Espírito Santo"),
    ("GO", "Goiás"), ("MA", "Maranhão"), ("MT", "Mato Grosso"), ("MS", "Mato Grosso do Sul"),
    ("MG", "Minas Gerais"), ("PA", "Pará"), ("PB", "Paraíba"), ("PR", "Paraná"),
    ("PE", "Pernambuco"), ("PI", "Piauí"), ("RJ", "Rio de Janeiro"), ("RN", "Rio Grande do Norte"),
    ("RS", "Rio Grande do Sul"), ("RO", "Rondônia"), ("RR", "Roraima"), ("SC", "Santa Catarina"),
    ("SP", "São Paulo"), ("SE", "Sergipe"), ("TO", "Tocantins"),
]


class LoginForm(forms.Form):
    email = forms.EmailField(
        label="E-mail",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "seu@email.com"}),
    )
    senha = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "••••••••"}),
    )


class BaseEnderecoForm(forms.Form):
    cep = forms.CharField(max_length=9, label="CEP", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "00000-000"}))
    logradouro = forms.CharField(max_length=255, label="Logradouro / Rua", widget=forms.TextInput(attrs={"class": "form-control"}))
    numero = forms.CharField(max_length=20, label="Número", widget=forms.TextInput(attrs={"class": "form-control"}))
    complemento = forms.CharField(max_length=100, required=False, label="Complemento", widget=forms.TextInput(attrs={"class": "form-control"}))
    bairro = forms.CharField(max_length=100, label="Bairro", widget=forms.TextInput(attrs={"class": "form-control"}))
    municipio = forms.CharField(max_length=100, label="Município / Cidade", widget=forms.TextInput(attrs={"class": "form-control"}))
    estado = forms.ChoiceField(choices=ESTADOS_CHOICES, label="Estado (UF)", widget=forms.Select(attrs={"class": "form-control"}))

    def get_endereco_dados(self) -> dict[str, str]:
        return {
            "cep": self.cleaned_data["cep"],
            "logradouro": self.cleaned_data["logradouro"],
            "numero": self.cleaned_data["numero"],
            "complemento": self.cleaned_data.get("complemento", ""),
            "bairro": self.cleaned_data["bairro"],
            "municipio": self.cleaned_data["municipio"],
            "estado": self.cleaned_data["estado"],
        }


class DoadorPFRegistroForm(BaseEnderecoForm):
    nome = forms.CharField(max_length=150, label="Nome Completo", widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label="E-mail", widget=forms.EmailInput(attrs={"class": "form-control"}))
    telefone = forms.CharField(max_length=20, label="Telefone / Celular", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "(82) 99999-9999"}))
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))
    confirmacao_senha = forms.CharField(label="Confirmação de Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))

    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmacao = cleaned_data.get("confirmacao_senha")
        if senha and confirmacao and senha != confirmacao:
            self.add_error("confirmacao_senha", "As senhas informadas não coincidem.")
        return cleaned_data


class DoadorPJRegistroForm(BaseEnderecoForm):
    razao_social = forms.CharField(max_length=255, label="Razão Social / Nome da Empresa", widget=forms.TextInput(attrs={"class": "form-control"}))
    cnpj = forms.CharField(max_length=18, label="CNPJ", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "00.000.000/0000-00"}))
    email = forms.EmailField(label="E-mail Corporativo", widget=forms.EmailInput(attrs={"class": "form-control"}))
    telefone = forms.CharField(max_length=20, label="Telefone", widget=forms.TextInput(attrs={"class": "form-control"}))
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))
    confirmacao_senha = forms.CharField(label="Confirmação de Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))

    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmacao = cleaned_data.get("confirmacao_senha")
        if senha and confirmacao and senha != confirmacao:
            self.add_error("confirmacao_senha", "As senhas informadas não coincidem.")
        return cleaned_data


class CooperativaRegistroForm(BaseEnderecoForm):
    razao_social = forms.CharField(max_length=255, label="Razão Social / Nome da Cooperativa", widget=forms.TextInput(attrs={"class": "form-control"}))
    cnpj = forms.CharField(max_length=18, label="CNPJ", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "00.000.000/0000-00"}))
    email = forms.EmailField(label="E-mail Institucional", widget=forms.EmailInput(attrs={"class": "form-control"}))
    telefone = forms.CharField(max_length=20, label="Telefone de Contato", widget=forms.TextInput(attrs={"class": "form-control"}))
    horario_atendimento = forms.CharField(max_length=100, label="Horário de Atendimento", widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: Seg a Sex, das 08h às 17h"}))
    tipos_equipamento_aceitos = forms.MultipleChoiceField(
        choices=TIPOS_EQUIPAMENTO_CHOICES,
        label="Tipos de Eletrônicos Aceitos",
        widget=forms.CheckboxSelectMultiple,
    )
    senha = forms.CharField(label="Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))
    confirmacao_senha = forms.CharField(label="Confirmação de Senha", widget=forms.PasswordInput(attrs={"class": "form-control"}))

    def clean(self):
        cleaned_data = super().clean()
        senha = cleaned_data.get("senha")
        confirmacao = cleaned_data.get("confirmacao_senha")
        if senha and confirmacao and senha != confirmacao:
            self.add_error("confirmacao_senha", "As senhas informadas não coincidem.")
        return cleaned_data


class PerfilUpdateForm(BaseEnderecoForm):
    telefone = forms.CharField(max_length=20, label="Telefone", widget=forms.TextInput(attrs={"class": "form-control"}))
    horario_atendimento = forms.CharField(max_length=100, required=False, label="Horário de Atendimento", widget=forms.TextInput(attrs={"class": "form-control"}))
    tipos_equipamento_aceitos = forms.MultipleChoiceField(
        choices=TIPOS_EQUIPAMENTO_CHOICES,
        required=False,
        label="Tipos de Eletrônicos Aceitos",
        widget=forms.CheckboxSelectMultiple,
    )
