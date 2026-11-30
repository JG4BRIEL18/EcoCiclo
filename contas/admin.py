from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from contas.models import (
    Endereco,
    PerfilCooperativa,
    PerfilDoadorPF,
    PerfilDoadorPJ,
    Usuario,
)


@admin.register(Usuario)
class CustomUsuarioAdmin(UserAdmin):
    list_display = ("username", "email", "tipo", "telefone", "is_anonimizado", "is_active", "is_staff")
    list_filter = ("tipo", "is_anonimizado", "is_active", "is_staff")
    search_fields = ("username", "email", "telefone", "first_name", "last_name")
    fieldsets = UserAdmin.fieldsets + (
        ("Dados EcoCiclo", {"fields": ("tipo", "telefone", "is_anonimizado")}),
    )


@admin.register(Endereco)
class EnderecoAdmin(admin.ModelAdmin):
    list_display = ("logradouro", "numero", "bairro", "municipio", "estado", "cep", "latitude", "longitude")
    search_fields = ("logradouro", "bairro", "municipio", "cep")
    list_filter = ("estado", "municipio")


@admin.register(PerfilDoadorPF)
class PerfilDoadorPFAdmin(admin.ModelAdmin):
    list_display = ("usuario", "endereco")
    search_fields = ("usuario__username", "usuario__email")


@admin.register(PerfilDoadorPJ)
class PerfilDoadorPJAdmin(admin.ModelAdmin):
    list_display = ("razao_social", "cnpj", "usuario", "endereco")
    search_fields = ("razao_social", "cnpj", "usuario__email")


@admin.register(PerfilCooperativa)
class PerfilCooperativaAdmin(admin.ModelAdmin):
    list_display = ("razao_social", "cnpj", "horario_atendimento", "usuario", "endereco")
    search_fields = ("razao_social", "cnpj", "usuario__email")
