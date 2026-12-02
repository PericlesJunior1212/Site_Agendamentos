from datetime import datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from servicos.models import Servico


class Agendamento(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        CONFIRMADO = "confirmado", "Confirmado"
        CANCELADO = "cancelado", "Cancelado"

    cliente_nome = models.CharField(max_length=100)
    cliente_telefone = models.CharField(max_length=20)
    servico = models.ForeignKey(Servico, on_delete=models.PROTECT)
    inicio = models.DateTimeField()
    # calculado automaticamente a partir da duração do serviço
    fim = models.DateTimeField(editable=False, blank=True, null=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDENTE
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["inicio"]

    def __str__(self):
        return f"{self.cliente_nome} - {self.servico} - {self.inicio:%d/%m %H:%M}"

    def clean(self):
        if not (self.servico_id and self.inicio):
            return

        self.fim = self.inicio + timedelta(minutes=self.servico.duracao_minutos)

        # só impede data no passado ao criar (permite editar histórico no admin)
        if self.pk is None and self.inicio < timezone.now():
            raise ValidationError("Não é possível agendar no passado.")

        # dois intervalos se sobrepõem quando: inicio_a < fim_b e fim_a > inicio_b
        conflito = (
            Agendamento.objects.filter(inicio__lt=self.fim, fim__gt=self.inicio)
            .exclude(status=self.Status.CANCELADO)
            .exclude(pk=self.pk)
        )
        if self.status != self.Status.CANCELADO and conflito.exists():
            raise ValidationError("Esse horário não está disponível.")

    def save(self, *args, **kwargs):
        self.full_clean()  # garante a validação também fora de formulários
        super().save(*args, **kwargs)


def horarios_livres(dia, servico, abertura=time(9), fechamento=time(18), passo=30):
    """Lista os inícios possíveis para um serviço em determinado dia."""
    duracao = timedelta(minutes=servico.duracao_minutos)
    tz = timezone.get_current_timezone()
    atual = timezone.make_aware(datetime.combine(dia, abertura), tz)
    limite = timezone.make_aware(datetime.combine(dia, fechamento), tz)

    ocupados = list(
        Agendamento.objects.filter(inicio__lt=limite, fim__gt=atual)
        .exclude(status=Agendamento.Status.CANCELADO)
        .values_list("inicio", "fim")
    )

    livres = []
    agora = timezone.now()
    while atual + duracao <= limite:
        fim = atual + duracao
        sobrepoe = any(i < fim and f > atual for i, f in ocupados)
        if atual > agora and not sobrepoe:
            livres.append(atual)
        atual += timedelta(minutes=passo)
    return livres