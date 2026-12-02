from django.contrib import admin

from .models import Agendamento


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ("cliente_nome", "servico", "inicio", "fim", "status")
    list_filter = ("status", "servico")
    search_fields = ("cliente_nome", "cliente_telefone")
    readonly_fields = ("fim",)