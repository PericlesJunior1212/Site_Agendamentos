from django.contrib import admin

from .models import Agendamento


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ("cliente_nome", "cliente_telefone", "servico", "inicio", "fim", "status")
    list_filter = ("status", "servico")
    search_fields = ("cliente_nome", "cliente_telefone")
    readonly_fields = ("fim",)
    actions = ["confirmar", "cancelar"]

    @admin.action(description="Confirmar agendamentos selecionados")
    def confirmar(self, request, queryset):
        # não reativa agendamentos cancelados, pois o horário pode já ter sido ocupado
        total = queryset.exclude(status=Agendamento.Status.CANCELADO).update(
            status=Agendamento.Status.CONFIRMADO
        )
        self.message_user(request, f"{total} agendamento(s) confirmado(s).")

    @admin.action(description="Cancelar agendamentos selecionados")
    def cancelar(self, request, queryset):
        total = queryset.update(status=Agendamento.Status.CANCELADO)
        self.message_user(request, f"{total} agendamento(s) cancelado(s).")