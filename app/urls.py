from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", views.entrar, name="login"),
    path("sair/", views.sair, name="sair"),
    path("produtos/", views.produtos, name="produtos"),
    path("produtos/novo/", views.produto_form, name="produto_novo"),
    path("produtos/<int:pk>/editar/", views.produto_form, name="produto_editar"),
    path("produtos/<int:pk>/status/", views.produto_status, name="produto_status"),
    path("ocorrencias/nova/", views.ocorrencia_nova, name="ocorrencia_nova"),
    path("ocorrencias/", views.ocorrencias, name="ocorrencias"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
