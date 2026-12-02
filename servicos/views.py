from django.shortcuts import render

from .models import Servico


def lista_servicos(request):
    servicos = Servico.objects.filter(ativo=True)
    return render(request, "servicos/lista.html", {"servicos": servicos})