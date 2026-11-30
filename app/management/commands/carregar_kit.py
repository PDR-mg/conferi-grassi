"""Carrega os dados do kit de partida (database/kit/dados.json).

Uso:
    py manage.py carregar_kit              # 20 produtos + 2 usuários
    py manage.py carregar_kit --exemplos   # + 13 ocorrências de exemplo para o dashboard
"""
import json
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from app.models import Ocorrencia, Produto, Usuario

ARQUIVO_KIT = settings.BASE_DIR / "database" / "kit" / "dados.json"

# Acessos do sistema: (login, senha, perfil, nome). A senha é gravada só como hash bcrypt.
ACESSOS = [
    ("caixa01", "caixa01", "operador", "Operadora de Caixa 01"),
    ("gestor01", "gestor01", "gestor", "Gestor 01"),
]

# (correto, lançado, quantidade, dias atrás, hora) — mesmos casos do gabarito.
# As datas contam a partir de hoje (2 = anteontem, 1 = ontem), sempre no passado:
# assim uma ocorrência registrada agora aparece no topo da lista.
EXEMPLOS = [
    ("1040", "1041", "3", 2, "15:10"),
    ("1040", "1041", "2", 2, "15:40"),
    ("1040", "1041", "4", 2, "16:05"),
    ("1040", "1031", "1", 2, "16:20"),
    ("1021", "1020", "4", 2, "15:25"),
    ("1021", "1020", "2", 2, "16:45"),
    ("1021", "1020", "3", 1, "08:15"),
    ("2010", "2011", "5", 2, "15:55"),
    ("2010", "2011", "2", 1, "08:40"),
    ("1010", "1011", "6", 2, "16:30"),
    ("1011", "1010", "2", 1, "09:05"),
    ("2031", "2030", "2", 1, "08:55"),
    ("3011", "3010", "3", 1, "09:20"),
]


class Command(BaseCommand):
    help = "Carrega produtos e usuários do kit de partida (e, opcionalmente, ocorrências de exemplo)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--exemplos", action="store_true",
            help="Também insere 13 ocorrências de exemplo (se ainda não houver nenhuma).",
        )

    @transaction.atomic
    def handle(self, *args, **opcoes):
        dados = json.loads(ARQUIVO_KIT.read_text(encoding="utf-8"))

        for p in dados["produtos"]:
            Produto.objects.update_or_create(
                codigo=p["codigo"],
                defaults={
                    "nome": p["nome"],
                    "categoria": p["categoria"],
                    "preco": Decimal(str(p["preco"])),
                    "imagem": p["imagem"],  # "imagens/<arquivo>.svg" dentro de public/
                    "status": p["status"],
                },
            )
        self.stdout.write(self.style.SUCCESS(f"{len(dados['produtos'])} produtos carregados."))

        for login, senha, perfil, nome in ACESSOS:
            usuario, _ = Usuario.objects.get_or_create(login=login)
            usuario.nome, usuario.perfil = nome, perfil
            usuario.set_password(senha)  # hash bcrypt; nada de senha em texto no banco
            usuario.save()
        self.stdout.write(self.style.SUCCESS(
            f"{len(ACESSOS)} usuários carregados: " + ", ".join(a[0] for a in ACESSOS)
        ))

        if opcoes["exemplos"]:
            self._exemplos()

    def _exemplos(self):
        if Ocorrencia.objects.exists():
            self.stdout.write(self.style.WARNING("Já existem ocorrências; exemplos não inseridos."))
            return
        operador = Usuario.objects.get(login="caixa01")
        produtos = {p.codigo: p for p in Produto.objects.all()}
        tz = timezone.get_current_timezone()
        hoje = timezone.localdate()
        for correto, errado, quantidade, dias_atras, hora in EXEMPLOS:
            o = Ocorrencia.objects.create(
                produto_correto=produtos[correto],
                produto_errado=produtos[errado],
                quantidade=Decimal(quantidade),
                usuario=operador,
            )
            # auto_now_add preenche "agora"; para os exemplos, usamos dias anteriores.
            dia = hoje - timedelta(days=dias_atras)
            data = timezone.make_aware(datetime.combine(dia, time.fromisoformat(hora)), tz)
            Ocorrencia.objects.filter(pk=o.pk).update(data_hora=data)
        self.stdout.write(self.style.SUCCESS(f"{len(EXEMPLOS)} ocorrências de exemplo inseridas."))
