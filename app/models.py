"""Modelo de dados: usuarios, produtos e ocorrencias (ver docs/modelo-er.md)."""
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models import Q

from .calculo import calcular_diferenca


class UsuarioManager(BaseUserManager):
    def create_user(self, login, senha=None, **extra):
        if not login:
            raise ValueError("O usuário é obrigatório.")
        usuario = self.model(login=login.strip().lower(), **extra)
        usuario.set_password(senha)
        usuario.save(using=self._db)
        return usuario


class Usuario(AbstractBaseUser):
    OPERADOR = "operador"
    GESTOR = "gestor"
    PERFIS = [(OPERADOR, "Operador de Caixa"), (GESTOR, "Gestor")]

    login = models.CharField("usuário", max_length=30, unique=True)
    nome = models.CharField(max_length=100)
    email = models.EmailField("e-mail", blank=True)
    perfil = models.CharField(max_length=10, choices=PERFIS, default=OPERADOR)
    is_active = models.BooleanField("ativo", default=True)
    # A coluna "password" herdada guarda o hash (bcrypt), nunca a senha em texto.

    objects = UsuarioManager()

    USERNAME_FIELD = "login"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    class Meta:
        db_table = "usuarios"
        verbose_name = "usuário"
        constraints = [
            models.CheckConstraint(
                condition=Q(perfil__in=["operador", "gestor"]), name="usuario_perfil_valido"
            )
        ]

    def __str__(self):
        return self.nome

    @property
    def eh_gestor(self):
        return self.perfil == self.GESTOR


class Produto(models.Model):
    CATEGORIAS = [("fruta", "Fruta"), ("legume", "Legume"), ("verdura", "Verdura")]
    ATIVO, INATIVO = "ativo", "inativo"
    STATUS = [(ATIVO, "Ativo"), (INATIVO, "Inativo")]

    codigo = models.CharField("código", max_length=10, unique=True)
    nome = models.CharField(max_length=100)
    categoria = models.CharField(max_length=10, choices=CATEGORIAS)
    preco = models.DecimalField("preço (R$/kg ou un.)", max_digits=10, decimal_places=2)
    # Kit: "imagens/<codigo>-<nome>.svg". Envio pela tela: "uploads/..." (validado no formulário).
    imagem = models.FileField(upload_to="uploads/", blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default=ATIVO)

    class Meta:
        db_table = "produtos"
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(condition=Q(preco__gt=0), name="produto_preco_positivo"),
            models.CheckConstraint(
                condition=Q(categoria__in=["fruta", "legume", "verdura"]),
                name="produto_categoria_valida",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["ativo", "inativo"]), name="produto_status_valido"
            ),
        ]

    def __str__(self):
        return f"{self.codigo} · {self.nome}"

    @property
    def ativo(self):
        return self.status == self.ATIVO


class Ocorrencia(models.Model):
    """Um erro no caixa: o produto que era (correto) e o que foi passado (lançado)."""

    produto_correto = models.ForeignKey(
        Produto, on_delete=models.PROTECT, related_name="ocorrencias_como_correto"
    )
    produto_errado = models.ForeignKey(
        Produto, on_delete=models.PROTECT, related_name="ocorrencias_como_errado",
        verbose_name="produto lançado",
    )
    quantidade = models.DecimalField(max_digits=10, decimal_places=3)  # unidades ou kg
    # Preços copiados no momento do registro: o custo do erro é o daquele dia.
    preco_correto = models.DecimalField(max_digits=10, decimal_places=2)
    preco_errado = models.DecimalField(max_digits=10, decimal_places=2)
    diferenca = models.DecimalField(max_digits=10, decimal_places=2)
    data_hora = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name="ocorrencias", verbose_name="operador"
    )
    observacao = models.CharField("observação", max_length=200, blank=True)  # pedido de quinta

    class Meta:
        db_table = "ocorrencias"
        ordering = ["-data_hora", "-id"]
        indexes = [models.Index(fields=["data_hora"], name="idx_ocorrencias_data")]
        constraints = [
            models.CheckConstraint(condition=Q(quantidade__gt=0), name="ocorrencia_qtd_positiva"),
            models.CheckConstraint(
                condition=~Q(produto_correto=models.F("produto_errado")),
                name="ocorrencia_produtos_diferentes",
            ),
        ]

    def __str__(self):
        return f"{self.produto_correto.nome} × {self.produto_errado.nome}"

    def save(self, *args, **kwargs):
        # A diferença é sempre calculada no servidor, nunca digitada.
        if self._state.adding:
            self.preco_correto = self.produto_correto.preco
            self.preco_errado = self.produto_errado.preco
            self.diferenca = calcular_diferenca(
                self.preco_correto, self.preco_errado, self.quantidade
            )
        super().save(*args, **kwargs)
