from django.urls import path
from . import views

# ESSA LINHA É O SEGREDO PARA O ERRO SUMIR:
app_name = "agendamentos" 

urlpatterns = [
    path("agendar/", views.agendar, name="agendar"),
    path("agendar/confirmar/", views.confirmar, name="confirmar"),
    path("agendar/sucesso/<int:pk>/", views.sucesso, name="sucesso"),
]