from decimal import Decimal, InvalidOperation

from django import forms
from django.contrib.auth import authenticate
from django.core.files.uploadedfile import UploadedFile
from django.core.validators import FileExtensionValidator

from .calculo import ler_quantidade
from .models import Ocorrencia, Produto

TAMANHO_MAX_IMAGEM = 2 * 1024 * 1024  # 2 MB


class LoginForm(forms.Form):
    usuario = forms.CharField(
        label="Usuário",
        max_length=30,
        widget=forms.TextInput(attrs={
            "autocomplete": "username", "autofocus": True, "autocapitalize": "none",
            "placeholder": "Ex.: caixa01",
        }),
    )
    senha = forms.CharField(
        label="Senha", widget=forms.PasswordInput(attrs={"autocomplete": "current-password"})
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.usuario = None
        super().__init__(*args, **kwargs)

    def clean(self):
        dados = super().clean()
        login, senha = dados.get("usuario"), dados.get("senha")
        if login and senha:
            self.usuario = authenticate(self.request, username=login.strip().lower(), password=senha)
            if self.usuario is None:
                # Mesma mensagem para usuário ou senha errados: não revela qual dos dois falhou.
                raise forms.ValidationError("Usuário ou senha incorretos.")
        return dados


class ProdutoForm(forms.ModelForm):
    preco = forms.CharField(
        label="Preço (R$)",
        widget=forms.TextInput(attrs={"inputmode": "decimal", "placeholder": "0,00"}),
    )
    imagem = forms.FileField(
        label="Imagem (PNG, JPG ou WEBP, até 2 MB)",
        required=False,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])],
        widget=forms.ClearableFileInput(attrs={"accept": "image/png,image/jpeg,image/webp"}),
    )

    class Meta:
        model = Produto
        fields = ["codigo", "nome", "categoria", "preco", "imagem", "status"]
        widgets = {
            "codigo": forms.TextInput(attrs={"inputmode": "numeric", "placeholder": "Ex.: 1040"}),
            "nome": forms.TextInput(attrs={"placeholder": "Ex.: Mamão papaia"}),
        }
        error_messages = {
            "codigo": {"unique": "Já existe um produto com este código."},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.preco is not None:
            self.initial["preco"] = f"{self.instance.preco:.2f}".replace(".", ",")

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip()
        if not codigo.isdigit():
            raise forms.ValidationError("O código deve ter apenas números.")
        return codigo

    def clean_nome(self):
        nome = self.cleaned_data["nome"].strip()
        if len(nome) < 2:
            raise forms.ValidationError("Informe o nome do produto.")
        return nome

    def clean_preco(self):
        texto = self.cleaned_data["preco"].strip().replace("R$", "").strip()
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            preco = Decimal(texto)
        except InvalidOperation:
            raise forms.ValidationError("Preço inválido. Use o formato 10,00.")
        if preco <= 0:
            raise forms.ValidationError("O preço deve ser maior que zero.")
        if preco.as_tuple().exponent < -2:
            raise forms.ValidationError("Use no máximo 2 casas decimais.")
        if preco >= Decimal("100000000"):
            raise forms.ValidationError("Preço muito alto.")
        return preco

    def clean_imagem(self):
        arquivo = self.cleaned_data.get("imagem")
        if isinstance(arquivo, UploadedFile) and arquivo.size > TAMANHO_MAX_IMAGEM:
            raise forms.ValidationError("A imagem deve ter no máximo 2 MB.")
        return arquivo


class OcorrenciaForm(forms.ModelForm):
    quantidade = forms.CharField(
        label="Quantidade (unidades ou kg)",
        widget=forms.TextInput(attrs={"inputmode": "decimal", "placeholder": "Ex.: 3 ou 1,5"}),
    )

    class Meta:
        model = Ocorrencia
        fields = ["produto_correto", "produto_errado", "quantidade", "observacao"]
        labels = {
            "produto_correto": "Produto correto (o que o cliente levou)",
            "produto_errado": "Produto lançado (o que foi passado no caixa)",
        }
        widgets = {
            "observacao": forms.TextInput(
                attrs={"placeholder": "Opcional. Ex.: cliente avisou no caixa", "maxlength": 200}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ativos = Produto.objects.filter(status=Produto.ATIVO).order_by("codigo")
        for campo in ("produto_correto", "produto_errado"):
            self.fields[campo].queryset = ativos
            self.fields[campo].empty_label = "Selecione…"
            self.fields[campo].error_messages["invalid_choice"] = (
                "Produto inválido ou inativo."
            )

    def clean_quantidade(self):
        qtd = ler_quantidade(self.cleaned_data["quantidade"])
        if qtd is None:
            raise forms.ValidationError(
                "Informe uma quantidade maior que zero (até 3 casas decimais, ex.: 1,5)."
            )
        return qtd

    def clean_observacao(self):
        return self.cleaned_data.get("observacao", "").strip()

    def clean(self):
        dados = super().clean()
        correto, errado = dados.get("produto_correto"), dados.get("produto_errado")
        if correto and errado and correto == errado:
            self.add_error("produto_errado", "O produto lançado deve ser diferente do correto.")
        return dados
