from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BuscaHorarioForm, DadosClienteForm
from .models import Agendamento, horarios_livres

def agendar(request):
    busca = BuscaHorarioForm(request.GET or None)
    contexto = {"busca": busca}

    if busca.is_valid():
        servico = busca.cleaned_data["servico"]
        dia = busca.cleaned_data["data"]
        contexto.update(
            servico=servico,
            dia=dia,
            horarios=horarios_livres(dia, servico),
            dados=DadosClienteForm(initial={"servico": servico}),
        )

    return render(request, "agendamentos/agendar.html", contexto)

@require_POST
def confirmar(request):
    form = DadosClienteForm(request.POST)

    if not form.is_valid():
        messages.error(request, "Confira os dados e escolha um horário.")
        return redirect("agendamentos:agendar")

    agendamento = Agendamento(**form.cleaned_data)
    try:
        # o save() roda a validação de conflito de horário do model
        agendamento.save()
    except ValidationError as erro:
        messages.error(request, " ".join(erro.messages))
        return redirect("agendamentos:agendar")

    return redirect("agendamentos:sucesso", pk=agendamento.pk)

def sucesso(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    return render(request, "agendamentos/sucesso.html", {"agendamento": agendamento})