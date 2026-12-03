from django import forms
from django.utils import timezone
from servicos.models import Servico

class BuscaHorarioForm(forms.Form):
    servico = forms.ModelChoiceField(
        queryset=Servico.objects.filter(ativo=True),
        label="Serviço",
        empty_label="Escolha um serviço",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    data = forms.DateField(
        label="Data",
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )

    def clean_data(self):
        dia = self.cleaned_data["data"]
        if dia < timezone.localdate():
            raise forms.ValidationError("Escolha uma data a partir de hoje.")
        return dia


class DadosClienteForm(forms.Form):
    servico = forms.ModelChoiceField(
        queryset=Servico.objects.filter(ativo=True),
        widget=forms.HiddenInput,
    )
    inicio = forms.DateTimeField()
    cliente_nome = forms.CharField(
        max_length=100,
        label="Seu nome",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    cliente_telefone = forms.CharField(
        max_length=20,
        label="WhatsApp / telefone",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )