# Guia passo a passo: Conferi+ Grassi feito à mão

Este guia ensina a construir o sistema **do zero, digitando tudo**: wireframe, diagrama ER, banco de dados, backend e frontend.
Stack: **Python + Django + SQLite + HTML + CSS + JavaScript**.

> Este guia usa uma versão **mais simples** que o projeto desta pasta, mas que cumpre todos os requisitos da prova.
> Todo o código abaixo foi testado: com os dados de exemplo, o dashboard mostra **R$ 88,01** e o operador recebe **403** no dashboard.

## Sumário

0. [Como usar este guia](#0-como-usar-este-guia)
1. [Entender o problema](#1-entender-o-problema)
2. [Preparar o computador](#2-preparar-o-computador)
3. [Wireframe](#3-wireframe)
4. [Diagrama ER](#4-diagrama-er)
5. [Criar o projeto Django](#5-criar-o-projeto-django)
6. [Banco de dados](#6-banco-de-dados)
7. [Backend](#7-backend)
8. [Frontend](#8-frontend)
9. [Rodar e testar](#9-rodar-e-testar)
10. [Git e GitHub](#10-git-e-github)
11. [Erros comuns](#11-erros-comuns)
12. [Perguntas do pitch](#12-perguntas-do-pitch)
13. [Extras se sobrar tempo](#13-extras-se-sobrar-tempo)
14. [Criar arquivos e pastas](#14-criar-arquivos-e-pastas)
15. [README do projeto](#15-readme-do-projeto)
16. [GitHub do zero](#16-github-do-zero)
17. [Copiar e colar no VS Code](#17-copiar-e-colar-no-vs-code)
18. [Pedido de mudança: campo observação](#18-pedido-de-mudança-campo-observação)
19. [GitHub com uma conta criada para você (outro computador)](#19-github-com-uma-conta-criada-para-você-outro-computador)
20. [Dúvidas frequentes](#20-dúvidas-frequentes)

---

## 0. Como usar este guia

- Siga **na ordem**. Cada parte depende da anterior.
- Quando aparecer um bloco de código, **digite o arquivo inteiro** com o nome indicado.
- Depois de cada parte, rode o sistema e veja se funciona antes de seguir.
- Faça um **commit** no final de cada parte (veja a seção 10).

Tempo aproximado:

| Parte | Tempo |
|---|---|
| Wireframe | 40 min |
| Diagrama ER | 30 min |
| Projeto + banco | 1 h |
| Backend | 1 h 30 |
| Frontend | 2 h |
| Testes e ajustes | 1 h |

---

## 1. Entender o problema

**A dor:** no caixa do Supermercado Grassi, as operadoras confundem frutas e legumes parecidos (mamão papaia e formosa, maçã Fuji e Gala) e passam o código errado. O estoque não fecha e ninguém sabe quanto isso custa.

**O sistema:** registra cada erro, calcula o prejuízo em reais e mostra ao gestor quais produtos mais confundem.

### Perfis

| Perfil | Usuário | Senha | Pode fazer |
|---|---|---|---|
| Operador de Caixa | `caixa01` | `caixa01` | Registrar ocorrência, cadastrar/editar/inativar produtos |
| Gestor | `gestor01` | `gestor01` | Tudo, inclusive dashboard e lista geral de ocorrências |

### Regras importantes

1. **Cálculo:** `diferença = (preço do produto correto − preço do produto lançado) × quantidade`
   - Exemplo: correto Mamão papaia (R$ 10,00), lançado Mamão formosa (R$ 6,00), quantidade 3 → **R$ 12,00**
   - Positivo: a loja perdeu dinheiro. Negativo: o cliente pagou a mais.
2. A quantidade pode ser inteira (3) ou em kg (1,5).
3. Código do produto **não pode repetir**. Preço **maior que zero**.
4. Produto não é apagado, é **inativado**. Inativo some da tela de ocorrência.
5. Data, hora e operador são preenchidos **pelo sistema**.
6. O operador **não pode** abrir o dashboard, nem digitando o endereço (bloqueio no servidor).
7. Dashboard: **top 5** produtos mais confundidos e **custo total**.
8. Tem que funcionar no **celular**.
9. Pedido de mudança do cliente: campo **observação** (opcional) na ocorrência. Ele é feito **por último**, na seção 18.

---

## 2. Preparar o computador

### 2.1 Instalar

| Programa | Onde baixar | Para quê |
|---|---|---|
| Python 3.12 ou mais novo | https://www.python.org/downloads/ (marque **"Add Python to PATH"**) | Linguagem do backend |
| VS Code | https://code.visualstudio.com/ | Editor de código |
| Git | https://git-scm.com/downloads | Versionamento |
| DB Browser for SQLite (opcional) | https://sqlitebrowser.org/ | Ver o banco por dentro |

### 2.2 Conferir no PowerShell

Abra o PowerShell e digite:

```powershell
py --version
git --version
```

Os dois devem mostrar um número de versão.

### 2.3 Extensões do VS Code (recomendadas)

- **Python** (Microsoft)
- **Django** (Baptiste Darthenay), para colorir os templates

---

## 3. Wireframe

Wireframe é o **rascunho das telas**, sem cores nem detalhes. Serve para planejar antes de programar.
Pode ser feito **no papel** (foto depois) ou no **Figma** (https://www.figma.com, grátis).

### 3.1 Telas obrigatórias

#### Tela 1: Login

```
+-----------------------------------+
|          Conferi+ Grassi          |
|  Registro de erros no caixa       |
|                                   |
|  [ mensagem de erro aqui ]        |
|                                   |
|  Usuário                          |
|  [______________________]         |
|  Senha                            |
|  [______________________]         |
|                                   |
|  [         Entrar         ]       |
+-----------------------------------+
```

#### Tela 2: Nova ocorrência (Operador e Gestor)

```
+---------------------------------------------------------------+
| Conferi+ Grassi     Nova ocorrência | Produtos | Sair         |
+---------------------------------------------------------------+
| Nova ocorrência                                               |
|                                                               |
| Produto correto      [ 1040 - Mamão papaia        v ]         |
| Produto lançado      [ 1041 - Mamão formosa       v ]         |
| Quantidade           [ 3      ]                               |
|                                                               |
| Diferença: R$ 12,00                                           |
| [ Registrar ]                                                 |
|                                                               |
| Minhas últimas ocorrências                                    |
| Data | Correto | Lançado | Qtd | Diferença                    |
+---------------------------------------------------------------+
```

#### Tela 3: Produtos (lista)

```
+---------------------------------------------------------------+
| Produtos                                  [ + Novo produto ]  |
| [ buscar por nome ou código ______ ] [Buscar]                 |
|                                                               |
| Img | Código | Nome         | Categoria | Preço  | Status | Ações          |
| [ ] | 1040   | Mamão papaia | Fruta     | 10,00  | Ativo  | Editar Inativar|
| [ ] | 1051   | Limão-sic.   | Fruta     | 12,90  | Inativo| Editar Ativar  |
+---------------------------------------------------------------+
```

#### Tela 4: Cadastro / edição de produto

```
+-----------------------------------+
| Novo produto                      |
|                                   |
| Código     [______]               |
|   ! Já existe um produto com      |   <- lugar da mensagem de erro
|     este código.                  |
| Nome       [________________]     |
| Categoria  [ Fruta        v ]     |
| Preço      [______]               |
|   ! O preço deve ser maior que 0  |   <- lugar da mensagem de erro
| Imagem     [Escolher arquivo]     |
| Status     [ Ativo        v ]     |
|                                   |
|        [Cancelar]  [Salvar]       |
+-----------------------------------+
```

#### Tela 5: Dashboard (só Gestor)

```
+---------------------------------------------------------------+
| Conferi+ Grassi  Dashboard | Nova ocorrência | Ocorrências | Produtos | Sair |
+---------------------------------------------------------------+
| +----------------+ +----------------+ +-------------+         |
| | Custo total    | | Custo em módulo| | Ocorrências |         |
| | R$ 88,01       | | R$ 94,01       | | 13          |         |
| +----------------+ +----------------+ +-------------+         |
|                                                               |
| Top 5 produtos mais confundidos                               |
| 1º Mamão papaia     4 vezes   R$ 39,51                        |
| 2º Maçã Fuji        3 vezes   R$ 18,00                        |
| 3º ...                                                        |
+---------------------------------------------------------------+
```

#### Tela 6: Celular (como o menu e a tabela ficam)

```
+-------------------+
| Conferi+    [☰]   |   <- menu vira botão
+-------------------+
| Produtos          |
| +---------------+ |
| | Código   1040 | |   <- cada linha da tabela vira um cartão
| | Nome  Mamão.. | |
| | Preço   10,00 | |
| +---------------+ |
+-------------------+
```

### 3.2 Checklist do wireframe

- [ ] Login, cadastro de produto e dashboard (as 3 obrigatórias)
- [ ] Campos do produto: código, nome, categoria, preço, imagem e status
- [ ] Lugar para mensagem de **erro** (código repetido e preço ≤ 0)
- [ ] Botões **Salvar** e **Cancelar**
- [ ] Menu do **Operador sem** o Dashboard
- [ ] Dashboard com **ranking** e **custo total**

### 3.3 Dicas para o Figma

1. Crie um arquivo novo → aperte `F` e escolha um **Frame** "Desktop" (1440×1024) e outro "iPhone" (390×844).
2. Use **retângulos** (`R`) para campos e botões e **texto** (`T`) para os rótulos.
3. Só cinza, preto e branco. Wireframe não tem cor.
4. Ligue as telas com setas (`Shift + L`) mostrando o fluxo: Login → Ocorrência / Dashboard.
5. Clique em **Share** → **Copy link** e coloque o link no README.

---

## 4. Diagrama ER

O diagrama ER mostra **as tabelas, os campos e como elas se ligam**.

### 4.1 Entidades e atributos

**USUARIOS**
| Campo | Tipo | Regra |
|---|---|---|
| id | inteiro | chave primária (PK) |
| username | texto | único |
| password | texto | **hash**, nunca a senha pura |
| perfil | texto | `operador` ou `gestor` |

**PRODUTOS**
| Campo | Tipo | Regra |
|---|---|---|
| id | inteiro | PK |
| codigo | texto | **único** |
| nome | texto | obrigatório |
| categoria | texto | `fruta`, `legume` ou `verdura` |
| preco | decimal (10,2) | **maior que zero** |
| imagem | texto | caminho do arquivo |
| status | texto | `ativo` ou `inativo` |

**OCORRENCIAS**
| Campo | Tipo | Regra |
|---|---|---|
| id | inteiro | PK |
| produto_correto_id | inteiro | **FK → produtos** |
| produto_errado_id | inteiro | **FK → produtos** |
| quantidade | decimal (10,3) | maior que zero (aceita kg) |
| diferenca | decimal (10,2) | calculada pelo sistema |
| data_hora | data e hora | automática |
| usuario_id | inteiro | **FK → usuarios** |

### 4.2 Relacionamentos

- Um **usuário** registra **várias** ocorrências (1:N).
- Um **produto** pode ser o **correto** em várias ocorrências (1:N).
- Um **produto** pode ser o **lançado** em várias ocorrências (1:N).

Por isso a ocorrência tem **duas** chaves estrangeiras para produtos.

### 4.3 Desenho

```
+-------------+          +------------------------+          +-------------+
|  USUARIOS   |          |      OCORRENCIAS       |          |  PRODUTOS   |
|-------------|          |------------------------|          |-------------|
| PK id       |1        N| PK id                  |N        1| PK id       |
| username UK |----------| FK usuario_id          |----------| codigo   UK |
| password    |          | FK produto_correto_id  |          | nome        |
| perfil      |          | FK produto_errado_id   |----------| categoria   |
+-------------+          | quantidade             |N        1| preco       |
                         | diferenca              |          | imagem      |
                         | data_hora              |          | status      |
                         +------------------------+          +-------------+
```

### 4.4 Como desenhar

- **Papel:** retângulo por tabela, PK sublinhada, linhas com `1` e `N` nas pontas.
- **draw.io** (https://app.diagrams.net): menu "Entity Relation" na esquerda.
- **Mermaid** (o GitHub desenha sozinho). Crie `docs/modelo-er.md` com:

````markdown
```mermaid
erDiagram
    USUARIOS ||--o{ OCORRENCIAS : registra
    PRODUTOS ||--o{ OCORRENCIAS : "produto correto"
    PRODUTOS ||--o{ OCORRENCIAS : "produto lancado"
    USUARIOS {
        int id PK
        string username UK
        string password
        string perfil
    }
    PRODUTOS {
        int id PK
        string codigo UK
        string nome
        string categoria
        decimal preco
        string imagem
        string status
    }
    OCORRENCIAS {
        int id PK
        int produto_correto_id FK
        int produto_errado_id FK
        decimal quantidade
        decimal diferenca
        datetime data_hora
        int usuario_id FK
    }
```
````

### 4.5 Modelo lógico (escreva no README ou no documento do ER)

- **usuarios** (<u>id</u>, username, password, perfil)
- **produtos** (<u>id</u>, codigo, nome, categoria, preco, imagem, status)
- **ocorrencias** (<u>id</u>, *produto_correto_id*, *produto_errado_id*, quantidade, diferenca, data_hora, *usuario_id*)

---

## 5. Criar o projeto Django

### 5.1 Pasta e ambiente virtual

No PowerShell:

```powershell
cd C:\Users\Aluno\Desktop
mkdir conferi-na-mao
cd conferi-na-mao
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Agora o começo da linha mostra `(.venv)`.

> Se der erro de "execução de scripts desabilitada", rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e responda `S`.

### 5.2 Instalar o Django e criar o projeto

```powershell
pip install django
pip freeze > requirements.txt
django-admin startproject config .
py manage.py startapp app
code .
```

> Atenção ao **ponto** no final de `startproject config .`

Estrutura criada:

```
conferi-na-mao/
  .venv/
  config/        <- configurações do projeto
  app/           <- onde fica o nosso código
  manage.py
  requirements.txt
```

### 5.3 Criar as pastas que faltam

```powershell
mkdir app\templates
mkdir app\static\css
mkdir app\static\js
mkdir app\management\commands
mkdir media\imagens
mkdir kit
ni app\management\__init__.py
ni app\management\commands\__init__.py
```

### 5.4 Copiar os arquivos do kit

Os dados e as imagens dos 20 produtos estão no projeto `@teste`:

```powershell
copy C:\Users\Aluno\Desktop\@teste\database\kit\dados.json kit\
copy C:\Users\Aluno\Desktop\@teste\public\imagens\*.svg media\imagens\
```

(Também estão na pasta da competição, em `03 Kit de partida`.)

### 5.5 Editar `config/settings.py`

Abra `config/settings.py` e faça **4 mudanças**:

**1)** Em `INSTALLED_APPS`, adicione `'app',` no final:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'app',
]
```

**2)** Troque o idioma:

```python
LANGUAGE_CODE = 'pt-br'
```

**3)** Troque o fuso horário:

```python
TIME_ZONE = 'America/Sao_Paulo'
```

**4)** No **final** do arquivo, adicione:

```python
# ---- Conferi+ Grassi ----
AUTH_USER_MODEL = 'app.Usuario'
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'inicio'
LOGOUT_REDIRECT_URL = 'login'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

O que cada linha faz:

| Linha | Significado |
|---|---|
| `AUTH_USER_MODEL` | Usa o nosso usuário (com o campo perfil) no lugar do padrão |
| `LOGIN_URL` | Para onde vai quem não está logado |
| `LOGIN_REDIRECT_URL` | Para onde vai depois de entrar |
| `LOGOUT_REDIRECT_URL` | Para onde vai depois de sair |
| `MEDIA_URL` / `MEDIA_ROOT` | Onde ficam as imagens dos produtos |

> **Não rode `migrate` ainda.** O `AUTH_USER_MODEL` precisa existir antes da primeira migração.

---

## 6. Banco de dados

O banco é **SQLite**: um arquivo `db.sqlite3` criado sozinho na pasta do projeto. O Django cria as tabelas a partir do arquivo `models.py`.

### 6.1 `app/models.py`

Apague o conteúdo e digite:

```python
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q


def calcular_diferenca(preco_correto, preco_lancado, quantidade):
    """(preço correto - preço lançado) x quantidade, arredondado em centavos."""
    valor = (preco_correto - preco_lancado) * quantidade
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class Usuario(AbstractUser):
    PERFIS = [("operador", "Operador de Caixa"), ("gestor", "Gestor")]
    perfil = models.CharField(max_length=10, choices=PERFIS, default="operador")

    class Meta:
        db_table = "usuarios"

    @property
    def eh_gestor(self):
        return self.perfil == "gestor"


class Produto(models.Model):
    CATEGORIAS = [("fruta", "Fruta"), ("legume", "Legume"), ("verdura", "Verdura")]
    STATUS = [("ativo", "Ativo"), ("inativo", "Inativo")]

    codigo = models.CharField("código", max_length=10, unique=True)
    nome = models.CharField(max_length=100)
    categoria = models.CharField(max_length=10, choices=CATEGORIAS)
    preco = models.DecimalField("preço", max_digits=10, decimal_places=2)
    imagem = models.FileField(upload_to="uploads/", blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="ativo")

    class Meta:
        db_table = "produtos"
        ordering = ["codigo"]
        constraints = [
            models.CheckConstraint(condition=Q(preco__gt=0), name="preco_maior_que_zero"),
        ]

    def __str__(self):
        preco = str(self.preco).replace(".", ",")
        return f"{self.codigo} - {self.nome} - R$ {preco}"


class Ocorrencia(models.Model):
    produto_correto = models.ForeignKey(
        Produto, on_delete=models.PROTECT, related_name="como_correto")
    produto_errado = models.ForeignKey(
        Produto, on_delete=models.PROTECT, related_name="como_errado",
        verbose_name="produto lançado")
    quantidade = models.DecimalField(max_digits=10, decimal_places=3)
    diferenca = models.DecimalField(max_digits=10, decimal_places=2)
    data_hora = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT)

    class Meta:
        db_table = "ocorrencias"
        ordering = ["-data_hora", "-id"]
        constraints = [
            models.CheckConstraint(condition=Q(quantidade__gt=0), name="quantidade_maior_que_zero"),
            models.CheckConstraint(condition=~Q(produto_correto=F("produto_errado")),
                                   name="produtos_diferentes"),
        ]

    def save(self, *args, **kwargs):
        # A diferença é calculada aqui, no servidor, com o preço do dia.
        if not self.pk:
            self.diferenca = calcular_diferenca(
                self.produto_correto.preco, self.produto_errado.preco, self.quantidade)
        super().save(*args, **kwargs)
```

Pontos para entender:

- `AbstractUser` já tem usuário, senha com **hash**, login e logout. Só acrescentamos `perfil`.
- `unique=True` no código impede código repetido **no banco**.
- `CheckConstraint` impede preço ≤ 0, quantidade ≤ 0 e produto correto igual ao lançado **no banco**.
- `on_delete=models.PROTECT` impede apagar um produto que tem ocorrência.
- `auto_now_add=True` preenche a data e a hora sozinho.
- O método `save` calcula a diferença no servidor. O operador nunca digita esse valor.

### 6.2 Criar as tabelas

```powershell
py manage.py makemigrations app
py manage.py migrate
```

Deve aparecer `Create model Usuario`, `Create model Produto`, `Create model Ocorrencia` e vários `OK`.

### 6.3 Comando para carregar o kit: `app/management/commands/carregar_kit.py`

```python
import json
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from app.models import Ocorrencia, Produto, Usuario

EXEMPLOS = [  # correto, lançado, quantidade, dias atrás (2 = anteontem, 1 = ontem), hora
    ("1040", "1041", "3", 2, "15:10"), ("1040", "1041", "2", 2, "15:40"),
    ("1040", "1041", "4", 2, "16:05"), ("1040", "1031", "1", 2, "16:20"),
    ("1021", "1020", "4", 2, "15:25"), ("1021", "1020", "2", 2, "16:45"),
    ("1021", "1020", "3", 1, "08:15"), ("2010", "2011", "5", 2, "15:55"),
    ("2010", "2011", "2", 1, "08:40"), ("1010", "1011", "6", 2, "16:30"),
    ("1011", "1010", "2", 1, "09:05"), ("2031", "2030", "2", 1, "08:55"),
    ("3011", "3010", "3", 1, "09:20"),
]


class Command(BaseCommand):
    help = "Carrega produtos e usuários do kit"

    def add_arguments(self, parser):
        parser.add_argument("--exemplos", action="store_true")

    def handle(self, *args, **opcoes):
        arquivo = settings.BASE_DIR / "kit" / "dados.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8"))

        for p in dados["produtos"]:
            Produto.objects.update_or_create(codigo=p["codigo"], defaults={
                "nome": p["nome"],
                "categoria": p["categoria"],
                "preco": Decimal(str(p["preco"])),
                "imagem": p["imagem"],
                "status": p["status"],
            })

        for login, senha, perfil in [("caixa01", "caixa01", "operador"),
                                     ("gestor01", "gestor01", "gestor")]:
            if not Usuario.objects.filter(username=login).exists():
                Usuario.objects.create_user(username=login, password=senha, perfil=perfil)

        if opcoes["exemplos"] and not Ocorrencia.objects.exists():
            operador = Usuario.objects.get(username="caixa01")
            hoje = timezone.localdate()
            for correto, errado, qtd, dias_atras, hora in EXEMPLOS:
                o = Ocorrencia.objects.create(
                    produto_correto=Produto.objects.get(codigo=correto),
                    produto_errado=Produto.objects.get(codigo=errado),
                    quantidade=Decimal(qtd), usuario=operador)
                dia = hoje - timedelta(days=dias_atras)
                data = timezone.make_aware(datetime.combine(dia, time.fromisoformat(hora)))
                Ocorrencia.objects.filter(pk=o.pk).update(data_hora=data)

        self.stdout.write(self.style.SUCCESS("Kit carregado!"))
```

Rode:

```powershell
py manage.py carregar_kit --exemplos
```

Resultado: 20 produtos, os usuários `caixa01` e `gestor01` e 13 ocorrências de exemplo.
Sem `--exemplos`, carrega só produtos e usuários.

As ocorrências de exemplo ficam com data de **anteontem e ontem** (contadas a partir do dia em que você roda o comando). Assim, uma ocorrência que você registrar hoje aparece **no topo** da lista, como deve ser.

### 6.4 Conferir o banco

```powershell
py manage.py shell
```

```python
from app.models import Produto, Ocorrencia, Usuario
Produto.objects.count()                          # 20
Produto.objects.filter(status="ativo").count()   # 19
Usuario.objects.get(username="caixa01").password # começa com pbkdf2_sha256$ (é o hash)
Ocorrencia.objects.count()                       # 13
exit()
```

Ou abra o arquivo `db.sqlite3` no **DB Browser for SQLite** e veja as tabelas `usuarios`, `produtos` e `ocorrencias`.

---

## 7. Backend

### 7.1 Formulários: `app/forms.py` (arquivo novo)

```python
from django import forms
from django.core.validators import FileExtensionValidator

from .models import Ocorrencia, Produto


class ProdutoForm(forms.ModelForm):
    imagem = forms.FileField(
        required=False,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])])

    class Meta:
        model = Produto
        fields = ["codigo", "nome", "categoria", "preco", "imagem", "status"]
        localized_fields = ["preco"]  # aceita 4,50 com vírgula
        error_messages = {"codigo": {"unique": "Já existe um produto com este código."}}

    def clean_preco(self):
        preco = self.cleaned_data["preco"]
        if preco <= 0:
            raise forms.ValidationError("O preço deve ser maior que zero.")
        return preco


class OcorrenciaForm(forms.ModelForm):
    class Meta:
        model = Ocorrencia
        fields = ["produto_correto", "produto_errado", "quantidade"]
        localized_fields = ["quantidade"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ativos = Produto.objects.filter(status="ativo")
        self.fields["produto_correto"].queryset = ativos
        self.fields["produto_errado"].queryset = ativos

    def clean_quantidade(self):
        qtd = self.cleaned_data["quantidade"]
        if qtd <= 0:
            raise forms.ValidationError("A quantidade deve ser maior que zero.")
        return qtd

    def clean(self):
        dados = super().clean()
        if dados.get("produto_correto") and dados.get("produto_correto") == dados.get("produto_errado"):
            self.add_error("produto_errado", "O produto lançado deve ser diferente do correto.")
        return dados
```

- `localized_fields` faz o campo aceitar **vírgula** (4,50 e 1,5).
- `clean_preco` e `clean_quantidade` mostram a mensagem de erro no campo.
- No formulário de ocorrência, só aparecem produtos **ativos**.

### 7.2 Telas (lógica): `app/views.py`

```python
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Sum
from django.db.models.functions import Abs
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import OcorrenciaForm, ProdutoForm
from .models import Ocorrencia, Produto


def somente_gestor(view):
    """Bloqueia no SERVIDOR: operador recebe 403 mesmo digitando a URL."""
    @login_required
    @wraps(view)
    def protegida(request, *args, **kwargs):
        if not request.user.eh_gestor:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return protegida


@login_required
def inicio(request):
    if request.user.eh_gestor:
        return redirect("dashboard")
    return redirect("ocorrencia_nova")


# ------------------------------------------------ produtos
@login_required
def produtos(request):
    lista = Produto.objects.all()
    busca = request.GET.get("q", "")
    if busca:
        lista = lista.filter(nome__icontains=busca) | lista.filter(codigo__startswith=busca)
    return render(request, "produtos.html", {"produtos": lista, "busca": busca})


@login_required
def produto_form(request, pk=None):
    produto = get_object_or_404(Produto, pk=pk) if pk else None
    form = ProdutoForm(request.POST or None, request.FILES or None, instance=produto)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Produto salvo com sucesso.")
        return redirect("produtos")
    return render(request, "produto_form.html", {"form": form, "produto": produto})


@login_required
@require_POST
def produto_status(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    produto.status = "inativo" if produto.status == "ativo" else "ativo"
    produto.save()
    messages.success(request, f"{produto.nome} agora está {produto.status}.")
    return redirect("produtos")


# ------------------------------------------------ ocorrências
@login_required
def ocorrencia_nova(request):
    form = OcorrenciaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ocorrencia = form.save(commit=False)
        ocorrencia.usuario = request.user  # operador vem do login
        ocorrencia.save()
        valor = str(ocorrencia.diferenca).replace(".", ",")
        messages.success(request, f"Ocorrência registrada: R$ {valor}")
        return redirect("ocorrencia_nova")
    precos = {p.pk: str(p.preco) for p in Produto.objects.filter(status="ativo")}
    minhas = Ocorrencia.objects.filter(usuario=request.user)[:5]
    return render(request, "ocorrencia.html", {"form": form, "precos": precos, "minhas": minhas})


@somente_gestor
def ocorrencias(request):
    lista = Ocorrencia.objects.select_related("produto_correto", "produto_errado", "usuario")
    return render(request, "ocorrencias.html", {"ocorrencias": lista})


@somente_gestor
def dashboard(request):
    ranking = (Ocorrencia.objects
               .values("produto_correto__nome")
               .annotate(vezes=Count("id"), custo=Sum("diferenca"))
               .order_by("-vezes", "-custo")[:5])
    totais = Ocorrencia.objects.aggregate(
        soma_real=Sum("diferenca"),
        soma_modulo=Sum(Abs("diferenca")),
        quantidade=Count("id"))
    return render(request, "dashboard.html", {"ranking": ranking, "totais": totais})
```

- `@login_required`: precisa estar logado.
- `@somente_gestor`: verifica o perfil **no servidor**. Se for operador, dá erro **403**.
- `values(...).annotate(Count(...))` é o **GROUP BY**: o ranking é contado no banco.
- `Sum("diferenca")` é a soma real. `Sum(Abs("diferenca"))` é a soma em módulo.

### 7.3 Endereços do app: `app/urls.py` (arquivo novo)

```python
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("sair/", auth_views.LogoutView.as_view(), name="sair"),
    path("produtos/", views.produtos, name="produtos"),
    path("produtos/novo/", views.produto_form, name="produto_novo"),
    path("produtos/<int:pk>/editar/", views.produto_form, name="produto_editar"),
    path("produtos/<int:pk>/status/", views.produto_status, name="produto_status"),
    path("ocorrencias/nova/", views.ocorrencia_nova, name="ocorrencia_nova"),
    path("ocorrencias/", views.ocorrencias, name="ocorrencias"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
```

O login e o logout usam as telas prontas do Django (`LoginView` e `LogoutView`).

### 7.4 Endereços do projeto: `config/urls.py`

Apague tudo e digite:

```python
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include("app.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

A última linha faz as imagens de `media/` aparecerem no navegador.

---

## 8. Frontend

Todos os templates ficam em `app/templates/`.

### 8.1 Modelo base: `app/templates/base.html`

Todas as telas "herdam" este arquivo (`{% extends "base.html" %}`). O menu e o CSS ficam só aqui.

```html
{% load static %}
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Conferi+ Grassi</title>
  <link rel="stylesheet" href="{% static 'css/estilo.css' %}">
</head>
<body>
  {% if user.is_authenticated %}
  <header class="topo">
    <a href="{% url 'inicio' %}" class="logo">Conferi+ Grassi</a>
    <button type="button" class="btn-menu" id="btn-menu">☰</button>
    <nav class="menu" id="menu">
      {% if user.eh_gestor %}<a href="{% url 'dashboard' %}">Dashboard</a>{% endif %}
      <a href="{% url 'ocorrencia_nova' %}">Nova ocorrência</a>
      {% if user.eh_gestor %}<a href="{% url 'ocorrencias' %}">Ocorrências</a>{% endif %}
      <a href="{% url 'produtos' %}">Produtos</a>
      <form method="post" action="{% url 'sair' %}">
        {% csrf_token %}
        <button type="submit" class="link">Sair ({{ user.username }})</button>
      </form>
    </nav>
  </header>
  {% endif %}

  <main class="conteudo">
    {% for m in messages %}<p class="aviso">{{ m }}</p>{% endfor %}
    {% block conteudo %}{% endblock %}
  </main>

  <script src="{% static 'js/app.js' %}"></script>
</body>
</html>
```

O link **Dashboard** só aparece para o gestor (`{% if user.eh_gestor %}`). Mas lembre-se: quem bloqueia de verdade é o `@somente_gestor` no servidor.

### 8.2 Login: `app/templates/login.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<div class="caixa login">
  <h1>Conferi+ Grassi</h1>
  <p class="suave">Registro de erros de código no caixa</p>

  {% if form.errors %}
    <p class="erro">Usuário ou senha incorretos.</p>
  {% endif %}

  <form method="post">
    {% csrf_token %}
    <label>Usuário <input type="text" name="username" required autofocus></label>
    <label>Senha <input type="password" name="password" required></label>
    <button type="submit" class="btn">Entrar</button>
  </form>
</div>
{% endblock %}
```

### 8.3 Lista de produtos: `app/templates/produtos.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<div class="titulo">
  <h1>Produtos</h1>
  <a href="{% url 'produto_novo' %}" class="btn">+ Novo produto</a>
</div>

<form method="get" class="busca">
  <input type="text" name="q" value="{{ busca }}" placeholder="Buscar por nome ou código">
  <button type="submit" class="btn">Buscar</button>
</form>

<table class="tabela">
  <thead>
    <tr><th>Imagem</th><th>Código</th><th>Nome</th><th>Categoria</th><th>Preço</th><th>Status</th><th>Ações</th></tr>
  </thead>
  <tbody>
  {% for p in produtos %}
    <tr class="{{ p.status }}">
      <td data-rotulo="Imagem">{% if p.imagem %}<img src="{{ p.imagem.url }}" alt="{{ p.nome }}" class="mini">{% endif %}</td>
      <td data-rotulo="Código">{{ p.codigo }}</td>
      <td data-rotulo="Nome">{{ p.nome }}</td>
      <td data-rotulo="Categoria">{{ p.get_categoria_display }}</td>
      <td data-rotulo="Preço">R$ {{ p.preco|floatformat:2 }}</td>
      <td data-rotulo="Status">{{ p.get_status_display }}</td>
      <td data-rotulo="Ações">
        <span class="acoes">
          <a href="{% url 'produto_editar' p.pk %}" class="link">Editar</a>
          <form method="post" action="{% url 'produto_status' p.pk %}" class="inline confirmar">
            {% csrf_token %}
            <button type="submit" class="link">{% if p.status == "ativo" %}Inativar{% else %}Ativar{% endif %}</button>
          </form>
        </span>
      </td>
    </tr>
  {% empty %}
    <tr><td colspan="7">Nenhum produto encontrado.</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
```

O atributo `data-rotulo` é usado no celular para mostrar o nome da coluna em cada cartão.

### 8.4 Cadastro de produto: `app/templates/produto_form.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<h1>{% if produto %}Editar produto{% else %}Novo produto{% endif %}</h1>

<form method="post" enctype="multipart/form-data" class="caixa formulario">
  {% csrf_token %}
  {{ form.as_p }}
  <div class="botoes">
    <a href="{% url 'produtos' %}" class="btn secundario">Cancelar</a>
    <button type="submit" class="btn">Salvar</button>
  </div>
</form>
{% endblock %}
```

`{{ form.as_p }}` desenha todos os campos e as mensagens de erro. `enctype="multipart/form-data"` é necessário para enviar imagem.

### 8.5 Nova ocorrência: `app/templates/ocorrencia.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<h1>Nova ocorrência</h1>
<p class="suave">Data, hora e operador são preenchidos pelo sistema.</p>

<form method="post" class="caixa formulario" id="form-ocorrencia">
  {% csrf_token %}
  {{ form.as_p }}
  <p class="previa">Diferença: <strong id="previa">R$ 0,00</strong></p>
  <button type="submit" class="btn">Registrar</button>
</form>

{{ precos|json_script:"precos" }}

<h2>Minhas últimas ocorrências</h2>
<table class="tabela">
  <thead><tr><th>Data</th><th>Correto</th><th>Lançado</th><th>Qtd.</th><th>Diferença</th></tr></thead>
  <tbody>
  {% for o in minhas %}
    <tr>
      <td data-rotulo="Data">{{ o.data_hora|date:"d/m/Y H:i" }}</td>
      <td data-rotulo="Correto">{{ o.produto_correto.nome }}</td>
      <td data-rotulo="Lançado">{{ o.produto_errado.nome }}</td>
      <td data-rotulo="Qtd.">{{ o.quantidade|floatformat:"-3" }}</td>
      <td data-rotulo="Diferença">R$ {{ o.diferenca|floatformat:2 }}</td>
    </tr>
  {% empty %}
    <tr><td colspan="5">Nenhuma ocorrência ainda.</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
```

`json_script` coloca os preços na página para o JavaScript calcular a prévia.

### 8.6 Lista geral de ocorrências: `app/templates/ocorrencias.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<h1>Ocorrências</h1>
<p class="suave">Da mais recente para a mais antiga.</p>

<table class="tabela">
  <thead>
    <tr><th>Data</th><th>Correto</th><th>Lançado</th><th>Qtd.</th><th>Diferença</th><th>Operador</th></tr>
  </thead>
  <tbody>
  {% for o in ocorrencias %}
    <tr>
      <td data-rotulo="Data">{{ o.data_hora|date:"d/m/Y H:i" }}</td>
      <td data-rotulo="Correto">{{ o.produto_correto.nome }}</td>
      <td data-rotulo="Lançado">{{ o.produto_errado.nome }}</td>
      <td data-rotulo="Qtd.">{{ o.quantidade|floatformat:"-3" }}</td>
      <td data-rotulo="Diferença">R$ {{ o.diferenca|floatformat:2 }}</td>
      <td data-rotulo="Operador">{{ o.usuario.username }}</td>
    </tr>
  {% empty %}
    <tr><td colspan="6">Nenhuma ocorrência.</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
```

### 8.7 Dashboard: `app/templates/dashboard.html`

```html
{% extends "base.html" %}
{% block conteudo %}
<h1>Dashboard</h1>

<div class="cartoes">
  <div class="cartao destaque">
    <span>Custo total (soma real)</span>
    <strong>R$ {{ totais.soma_real|default:0|floatformat:2 }}</strong>
  </div>
  <div class="cartao">
    <span>Custo total (em módulo)</span>
    <strong>R$ {{ totais.soma_modulo|default:0|floatformat:2 }}</strong>
  </div>
  <div class="cartao">
    <span>Ocorrências</span>
    <strong>{{ totais.quantidade }}</strong>
  </div>
</div>

<h2>Top 5 produtos mais confundidos</h2>
<table class="tabela">
  <thead><tr><th>Posição</th><th>Produto correto</th><th>Vezes</th><th>Custo</th></tr></thead>
  <tbody>
  {% for r in ranking %}
    <tr>
      <td data-rotulo="Posição">{{ forloop.counter }}º</td>
      <td data-rotulo="Produto">{{ r.produto_correto__nome }}</td>
      <td data-rotulo="Vezes">{{ r.vezes }}</td>
      <td data-rotulo="Custo">R$ {{ r.custo|floatformat:2 }}</td>
    </tr>
  {% empty %}
    <tr><td colspan="4">Sem ocorrências ainda.</td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
```

### 8.8 Acesso negado: `app/templates/403.html`

O Django usa este arquivo sozinho quando dá erro 403.

```html
{% extends "base.html" %}
{% block conteudo %}
<div class="caixa login">
  <h1>Acesso negado (403)</h1>
  <p>Seu perfil não tem permissão para abrir esta página.</p>
  <a href="/" class="btn">Voltar</a>
</div>
{% endblock %}
```

### 8.9 CSS: `app/static/css/estilo.css`

```css
/* ---------- cores ---------- */
:root {
  --verde: #2E7D4F;
  --verde-escuro: #14462F;
  --fundo: #F4F6F5;
  --borda: #DDE3E8;
  --texto: #0B1F33;
  --suave: #5C6B80;
  --erro: #C62828;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  font-family: Arial, sans-serif;
  background: var(--fundo);
  color: var(--texto);
}

/* ---------- topo e menu ---------- */
.topo {
  background: var(--verde-escuro);
  padding: 12px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
}
.logo { color: #fff; font-weight: bold; font-size: 20px; text-decoration: none; }
.menu { display: flex; gap: 16px; align-items: center; }
.menu a, .menu .link { color: #fff; text-decoration: none; }
.btn-menu { display: none; }

/* ---------- conteúdo ---------- */
.conteudo { max-width: 1100px; margin: 0 auto; padding: 20px; }
.suave { color: var(--suave); }
.titulo { display: flex; justify-content: space-between; align-items: center; }
.caixa {
  background: #fff;
  border: 1px solid var(--borda);
  border-radius: 12px;
  padding: 20px;
}
.login { max-width: 380px; margin: 60px auto; }
.aviso { background: #E3F4E8; color: var(--verde); padding: 10px; border-radius: 8px; }
.erro, .errorlist { color: var(--erro); font-weight: bold; }

/* ---------- formulários ---------- */
label { display: block; font-weight: bold; margin-bottom: 12px; }
input, select {
  display: block;
  width: 100%;
  padding: 10px;
  margin-top: 4px;
  border: 1px solid var(--borda);
  border-radius: 8px;
  font-size: 16px;
}
.botoes { display: flex; gap: 10px; justify-content: flex-end; }
.busca { display: flex; gap: 10px; margin-bottom: 16px; }
.busca input { margin: 0; }
.inline { display: inline; }
.previa { font-size: 20px; }

/* ---------- botões ---------- */
.btn {
  display: inline-block;
  background: var(--verde);
  color: #fff;
  border: none;
  border-radius: 8px;
  padding: 10px 18px;
  font-size: 16px;
  text-decoration: none;
  cursor: pointer;
}
.btn.secundario { background: #fff; color: var(--verde); border: 1px solid var(--verde); }
.link { background: none; border: none; color: var(--verde); cursor: pointer; font-size: 15px; text-decoration: none; }
.acoes { display: inline-flex; gap: 14px; align-items: center; }

/* ---------- tabelas ---------- */
.tabela { width: 100%; border-collapse: collapse; background: #fff; margin-bottom: 20px; }
.tabela th, .tabela td { padding: 10px; border-bottom: 1px solid var(--borda); text-align: left; }
.tabela th { background: #EEF2F0; }
.mini { width: 48px; height: 48px; border-radius: 8px; }
tr.inativo { color: var(--suave); background: #F0F0F0; }

/* ---------- dashboard ---------- */
.cartoes { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 20px; }
.cartao { background: #fff; border: 1px solid var(--borda); border-radius: 12px; padding: 16px; }
.cartao span { display: block; color: var(--suave); }
.cartao strong { font-size: 28px; }
.cartao.destaque { background: var(--verde-escuro); color: #fff; }
.cartao.destaque span { color: #CDE5D6; }

/* ---------- celular (até 700px) ---------- */
@media (max-width: 700px) {
  .btn-menu {
    display: block;
    background: none;
    border: 1px solid #fff;
    color: #fff;
    font-size: 22px;
    border-radius: 8px;
    padding: 4px 10px;
  }
  .menu { display: none; width: 100%; flex-direction: column; align-items: flex-start; padding-top: 10px; }
  .menu.aberto { display: flex; }
  .cartoes { grid-template-columns: 1fr; }

  /* tabela vira cartões: sem rolagem para o lado */
  .tabela thead { display: none; }
  .tabela tr { display: block; border-bottom: 2px solid var(--borda); padding: 8px 0; }
  .tabela td { display: flex; justify-content: space-between; border: none; padding: 4px 10px; }
  .tabela td::before { content: attr(data-rotulo); font-weight: bold; color: var(--suave); }
}
```

A parte `@media (max-width: 700px)` é o **responsivo**: no celular o menu vira o botão ☰ e cada linha da tabela vira um cartão.

#### Observação: como o responsivo funciona, parte por parte

O sistema **tem que funcionar no celular** (a banca abre a 390 px de largura). São 7 peças, e todas já estão no código acima:

**1. A linha `viewport` no `base.html`**

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Sem ela, o celular finge ser uma tela de computador e mostra tudo minúsculo. **Nunca apague esta linha.**

**2. Tamanhos que se adaptam**

```css
* { box-sizing: border-box; }
.conteudo { max-width: 1100px; margin: 0 auto; padding: 20px; }
input, select { width: 100%; }
```

- `box-sizing: border-box`: o `padding` e a borda ficam **dentro** da largura, assim um campo com `width: 100%` não passa da tela.
- `max-width` (e não `width`): no computador o conteúdo para em 1100 px; no celular ele encolhe sozinho.
- Campos com `width: 100%` ocupam a largura que tiver.
- `font-size: 16px` nos campos: abaixo disso, o iPhone dá zoom sozinho ao tocar no campo.

**3. O topo que quebra linha**

```css
.topo { display: flex; justify-content: space-between; flex-wrap: wrap; }
```

`flex-wrap: wrap` deixa o menu descer para a linha de baixo quando não cabe.

**4. Os cartões do dashboard: 3 colunas → 1 coluna**

```css
.cartoes { display: grid; grid-template-columns: repeat(3, 1fr); }      /* computador */
@media (max-width: 700px) { .cartoes { grid-template-columns: 1fr; } }  /* celular */
```

**5. A regra `@media`: "só no celular"**

```css
@media (max-width: 700px) {
  /* tudo aqui dentro só vale quando a tela tem até 700 px */
}
```

Tudo que está **dentro** das chaves só vale em telas pequenas. Fora dela, vale sempre.

**6. O menu ☰ (CSS + JavaScript juntos)**

- No CSS: no celular o `.menu` fica escondido (`display: none`) e o `.btn-menu` aparece.
- No CSS: `.menu.aberto { display: flex; }` mostra o menu quando ele tem a classe `aberto`.
- No JavaScript (parte 1 do `app.js`): o clique no ☰ coloca ou tira a classe `aberto` com `classList.toggle`.

**7. A tabela vira cartões (sem rolagem para o lado)**

```css
.tabela thead { display: none; }                         /* some o cabeçalho */
.tabela tr { display: block; }                            /* cada linha vira um bloco */
.tabela td { display: flex; justify-content: space-between; }
.tabela td::before { content: attr(data-rotulo); }        /* escreve o nome da coluna */
```

O `::before` escreve na frente de cada célula o texto do atributo `data-rotulo`. Por isso **toda `<td>` precisa de `data-rotulo="Nome da coluna"`**. Se esquecer, a célula aparece sem o nome no celular.

#### Como testar o responsivo

1. Com o sistema aberto no Chrome ou no Edge, aperte `F12`.
2. Aperte `Ctrl + Shift + M` (ou clique no ícone de celular no topo do painel).
3. No alto da tela, escolha **iPhone 12 Pro** ou digite a largura **390**.
4. Abra **cada tela** e confira:

| Conferir | Certo |
|---|---|
| Rolagem para o lado | **Não pode existir.** Tente arrastar para a direita: não pode mexer |
| Menu | Aparece o ☰; ao tocar, abre a lista de links |
| Tabelas | Cada linha vira um cartão, com o nome da coluna à esquerda |
| Formulários | Campos ocupam a largura toda e dá para tocar nos botões |
| Dashboard | Os 3 cartões ficam um embaixo do outro |

5. Teste exato da rolagem: na aba **Console** do `F12`, digite e aperte `Enter`:

```javascript
document.documentElement.scrollWidth
```

Tem que dar **390** (a largura da tela). Se der mais, alguma coisa está passando da tela.

**Regra para tudo que você criar depois:** toda página nova usa `{% extends "base.html" %}` (para ter o `viewport` e o CSS), toda tabela nova usa `class="tabela"` e toda `<td>` tem `data-rotulo`.

### 8.10 JavaScript: `app/static/js/app.js`

```javascript
// 1) Menu do celular: abre e fecha ao clicar no ☰
const btnMenu = document.getElementById("btn-menu");
if (btnMenu) {
  btnMenu.addEventListener("click", function () {
    document.getElementById("menu").classList.toggle("aberto");
  });
}

// 2) Pergunta antes de inativar/ativar um produto
document.querySelectorAll("form.confirmar").forEach(function (form) {
  form.addEventListener("submit", function (evento) {
    if (!confirm("Tem certeza que deseja mudar o status deste produto?")) {
      evento.preventDefault();
    }
  });
});

// 3) Prévia do cálculo na tela de ocorrência
//    (só mostra; quem grava o valor certo é o servidor)
const formOcorrencia = document.getElementById("form-ocorrencia");
if (formOcorrencia) {
  const precos = JSON.parse(document.getElementById("precos").textContent);
  const correto = document.getElementById("id_produto_correto");
  const errado = document.getElementById("id_produto_errado");
  const quantidade = document.getElementById("id_quantidade");
  const previa = document.getElementById("previa");

  function calcular() {
    const pc = parseFloat(precos[correto.value]);
    const pe = parseFloat(precos[errado.value]);
    const qtd = parseFloat(quantidade.value.replace(",", "."));
    if (isNaN(pc) || isNaN(pe) || isNaN(qtd)) {
      previa.textContent = "R$ 0,00";
      return;
    }
    const diferenca = (pc - pe) * qtd;
    previa.textContent = "R$ " + diferenca.toFixed(2).replace(".", ",");
  }

  correto.addEventListener("change", calcular);
  errado.addEventListener("change", calcular);
  quantidade.addEventListener("input", calcular);
}
```

---

## 9. Rodar e testar

### 9.1 Iniciar o servidor

```powershell
py manage.py runserver
```

Abra **http://127.0.0.1:8000** no navegador. Para parar: `Ctrl + C`.

### 9.2 Teste manual (confira um por um)

| # | Faça isto | Tem que acontecer |
|---|---|---|
| 1 | Entrar com `caixa01` e senha errada | "Usuário ou senha incorretos." |
| 2 | Entrar com `caixa01` / `caixa01` | Abre "Nova ocorrência", menu **sem** Dashboard |
| 3 | Como caixa01, digitar `http://127.0.0.1:8000/dashboard/` | **Acesso negado (403)** |
| 4 | Ocorrência: correto 1040, lançado 1041, qtd 3 | **R$ 12,00** |
| 5 | Ocorrência: correto 1011, lançado 1010, qtd 2 | **R$ -3,00** |
| 6 | Ocorrência: correto 1040, lançado 1041, qtd 1,5 | **R$ 6,00** |
| 7 | Mesmo produto nos dois campos | Erro "deve ser diferente" |
| 8 | Quantidade 0 | Erro "maior que zero" |
| 9 | Produtos: cadastrar código 1040 | "Já existe um produto com este código." |
| 10 | Produtos: cadastrar preço 0 | "O preço deve ser maior que zero." |
| 11 | Editar o preço de um produto | Novo preço aparece na lista |
| 12 | Inativar um produto | Fica cinza na lista e some da tela de ocorrência |
| 13 | Entrar com `gestor01` / `gestor01` | Abre o Dashboard |
| 14 | Dashboard com os 13 exemplos | **R$ 88,01** (real), **R$ 94,01** (módulo), 1º Mamão papaia |
| 15 | Ocorrências | A mais recente aparece primeiro |
| 16 | `F12` → ícone de celular → largura 390 | Sem rolagem para o lado, menu ☰ funciona |

### 9.3 Testes automáticos: `app/tests.py`

```python
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase

from .models import Ocorrencia, Produto


class SistemaTest(TestCase):
    def setUp(self):
        call_command("carregar_kit", stdout=open("nul", "w"))

    def entrar(self, usuario, senha):
        self.client.post("/login/", {"username": usuario, "password": senha})

    def registrar(self, correto, errado, qtd):
        return self.client.post("/ocorrencias/nova/", {
            "produto_correto": Produto.objects.get(codigo=correto).pk,
            "produto_errado": Produto.objects.get(codigo=errado).pk,
            "quantidade": qtd,
        })

    def test_kit(self):
        self.assertEqual(Produto.objects.count(), 20)
        self.assertEqual(Produto.objects.filter(status="ativo").count(), 19)

    def test_operador_bloqueado(self):
        self.entrar("caixa01", "caixa01")
        self.assertEqual(self.client.get("/dashboard/").status_code, 403)
        self.assertEqual(self.client.get("/ocorrencias/").status_code, 403)

    def test_calculos(self):
        self.entrar("caixa01", "caixa01")
        self.registrar("1040", "1041", "3")
        self.registrar("1011", "1010", "2")
        self.registrar("1040", "1041", "1,5")
        valores = list(Ocorrencia.objects.order_by("id").values_list("diferenca", flat=True))
        self.assertEqual(valores, [Decimal("12.00"), Decimal("-3.00"), Decimal("6.00")])

    def test_validacoes(self):
        self.entrar("caixa01", "caixa01")
        self.registrar("1040", "1040", "3")
        self.registrar("1040", "1041", "0")
        self.assertEqual(Ocorrencia.objects.count(), 0)

    def test_produto_preco_zero_e_codigo_repetido(self):
        self.entrar("gestor01", "gestor01")
        r = self.client.post("/produtos/novo/", {"codigo": "1040", "nome": "X", "categoria": "fruta",
                                                 "preco": "0", "status": "ativo"})
        self.assertContains(r, "Já existe um produto com este código.")
        self.assertContains(r, "O preço deve ser maior que zero.")
```

Rode:

```powershell
py manage.py test app
```

Tem que terminar com **OK**.

### 9.4 Zerar o banco (se precisar)

```powershell
del db.sqlite3
py manage.py migrate
py manage.py carregar_kit --exemplos
```

---

## 10. Git e GitHub

### 10.1 Arquivo `.gitignore` (na raiz do projeto)

```
.venv/
__pycache__/
*.pyc
db.sqlite3
media/uploads/
```

### 10.2 Primeira vez

```powershell
git init -b main
git config user.name "Seu Nome"
git config user.email "seu-email@exemplo.com"
git add .
git commit -m "chore: estrutura do projeto Django"
```

### 10.3 Commits ao longo do trabalho (um por parte)

```
docs: wireframe das telas
docs: diagrama ER
chore: estrutura do projeto Django
feat: modelos usuarios, produtos e ocorrencias
feat: carga dos dados do kit
feat: login com perfis operador e gestor
feat: cadastro, edição e inativação de produtos
feat: registro de ocorrência com cálculo
feat: dashboard com ranking e custo total
style: layout responsivo
test: testes automáticos
docs: README
feat: observação opcional na ocorrência (pedido do cliente, seção 18)
```

Para cada um:

```powershell
git add .
git commit -m "feat: mensagem que diz o que mudou"
```

### 10.4 Enviar para o GitHub

1. Crie o repositório vazio em https://github.com/new (sem README, sem .gitignore, sem licença).
2. No PowerShell:

```powershell
git remote add origin https://github.com/SEU-USUARIO/NOME-DO-REPO.git
git push -u origin main
```

Depois, para enviar novos commits: `git push`.

---

## 11. Erros comuns

| Erro | Causa | Solução |
|---|---|---|
| `py` não é reconhecido | Python sem PATH | Reinstale marcando "Add Python to PATH" |
| `No module named django` | Ambiente virtual desligado | `.\.venv\Scripts\Activate.ps1` |
| `TemplateDoesNotExist` | Template fora de `app/templates/` ou nome errado | Confira a pasta e o nome |
| `NoReverseMatch` | `{% url 'nome' %}` com nome que não existe em `urls.py` | Confira o `name=` em `app/urls.py` |
| `no such table` | Faltou migrar | `py manage.py migrate` |
| `InconsistentMigrationHistory` / erro com `AUTH_USER_MODEL` | Migrou antes de criar o Usuario | Apague `db.sqlite3` e `app/migrations/0001_*.py`, rode `makemigrations` e `migrate` de novo |
| CSS não carrega | Esqueceu `{% load static %}` ou o arquivo está fora de `app/static/` | Confira e reinicie o servidor |
| Imagem não aparece | Faltou copiar para `media/imagens/` ou a linha `static(...)` no `config/urls.py` | Confira os dois |
| `CSRF verification failed` | Formulário sem `{% csrf_token %}` | Adicione dentro do `<form method="post">` |
| Porta ocupada | Outro servidor rodando | `py manage.py runserver 8001` |

---

## 12. Perguntas do pitch

| Pergunta | Resposta curta |
|---|---|
| Por que a ocorrência tem duas ligações com produtos? | Porque cada erro envolve dois produtos: o certo e o que foi passado. |
| Por que gravar a diferença em vez de calcular toda vez? | O preço pode mudar; o custo do erro é o daquele dia. |
| Como o operador é impedido de ver o dashboard? | O decorador `somente_gestor` confere o perfil no servidor e devolve 403. Não é só esconder o link. |
| O que acontece se apagar um produto com ocorrências? | Não deixa (`PROTECT`). Por isso inativamos em vez de apagar. |
| Como a senha é guardada? | Com hash (PBKDF2 do Django). Nunca em texto puro. |
| Como somou o custo total? | Soma real: perdas e cobranças a mais se compensam. Mostro também a soma em módulo, que é o tamanho total do erro. |
| Como o ranking é calculado? | No banco, com GROUP BY no produto correto (`values().annotate(Count())`). |
| O que mudou com o pedido do cliente? | Campo `observacao` no modelo, uma migração nova, o campo no formulário e a coluna na listagem (seção 18). |

Roteiro de 5 minutos: a dor (45 s) → demonstração com os dois perfis e o celular (2 min 45) → banco e wireframe (1 min) → limites (30 s).

---

## 13. Extras se sobrar tempo

Por ordem de valor:

1. **Filtro por data** no dashboard e na lista de ocorrências (`?de=...&ate=...` + `filter(data_hora__date__gte=...)`).
2. **Imagens lado a lado** dos dois produtos na tela de ocorrência.
3. **Pares mais trocados** no dashboard (`values("produto_correto__nome", "produto_errado__nome")`).
4. **Gráfico de barras** simples com `<div>` e `width` em porcentagem.
5. **Paginação** da lista de ocorrências (`django.core.paginator.Paginator`).

O projeto completo desta pasta (`@teste`) tem todos esses extras prontos, se quiser consultar depois de terminar.

---

## 14. Criar arquivos e pastas

Você pode criar os arquivos **pelo VS Code** (clicando) ou **pelo PowerShell** (colando um comando que cria tudo de uma vez). Escolha um dos dois.

### 14.1 Abrir o projeto e o terminal no VS Code

1. Abra o VS Code.
2. Menu **File → Open Folder...** (Arquivo → Abrir Pasta) e escolha `C:\Users\Aluno\Desktop\conferi-na-mao`.
3. Se perguntar "Do you trust the authors...?", clique em **Yes, I trust the authors**.
4. Abra o terminal dentro do VS Code: menu **Terminal → New Terminal**, ou o atalho `` Ctrl + ` `` (a tecla do acento grave, ao lado do 1).
5. O terminal abre embaixo, já dentro da pasta do projeto. Ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

> **Importante:** toda vez que fechar e abrir o terminal de novo, rode esse comando outra vez. Se o começo da linha não mostrar `(.venv)`, o Django não vai funcionar.

### 14.2 Criar pelo VS Code (clicando)

Na barra da esquerda (Explorer, ícone de folhas, atalho `Ctrl + Shift + E`):

- **Criar uma pasta:** clique com o botão direito na pasta onde ela vai ficar (por exemplo `app`) → **New Folder...** → digite o nome (por exemplo `templates`) → `Enter`.
- **Criar um arquivo:** clique com o botão direito na pasta → **New File...** → digite o nome com a extensão (por exemplo `forms.py`) → `Enter`.
- **Atalho:** dá para criar pasta e arquivo de uma vez digitando o caminho no nome, por exemplo `static/css/estilo.css`.
- **Salvar:** `Ctrl + S`. Um ponto branco na aba do arquivo significa que ele **não está salvo**.
- **Salvar todos:** `Ctrl + K` e depois `S`.

### 14.3 Criar pelo PowerShell (tudo de uma vez)

Rode isto **depois** do `django-admin startproject config .` e do `py manage.py startapp app` (seção 5.2), dentro da pasta do projeto. Copie o bloco inteiro e cole no terminal:

```powershell
$pastas = @(
  "app\templates",
  "app\static\css",
  "app\static\js",
  "app\management\commands",
  "media\imagens",
  "kit",
  "docs"
)
foreach ($p in $pastas) { New-Item -ItemType Directory -Force $p | Out-Null }

$arquivos = @(
  "app\forms.py",
  "app\urls.py",
  "app\management\__init__.py",
  "app\management\commands\__init__.py",
  "app\management\commands\carregar_kit.py",
  "app\templates\base.html",
  "app\templates\login.html",
  "app\templates\produtos.html",
  "app\templates\produto_form.html",
  "app\templates\ocorrencia.html",
  "app\templates\ocorrencias.html",
  "app\templates\dashboard.html",
  "app\templates\403.html",
  "app\static\css\estilo.css",
  "app\static\js\app.js",
  "docs\modelo-er.md",
  "README.md",
  ".gitignore"
)
foreach ($a in $arquivos) {
  if (-not (Test-Path $a)) {
    New-Item -ItemType File $a | Out-Null
    Write-Host "criado: $a"
  } else {
    Write-Host "ja existe (nao mexi): $a"
  }
}
```

O que ele faz:

- Cria todas as pastas que faltam.
- Cria todos os arquivos **vazios** que o projeto precisa.
- Se um arquivo já existir, **não apaga nem muda**: só avisa "ja existe".

Os arquivos que o Django já criou (`app/models.py`, `app/views.py`, `app/tests.py`, `config/settings.py`, `config/urls.py`) você só **abre e troca o conteúdo**.

> Este bloco substitui os comandos `mkdir` e `ni` da seção 5.3. Use um ou outro.

### 14.4 Abrir um arquivo pelo terminal

```powershell
code app\forms.py
```

Abre o arquivo no VS Code. Funciona com qualquer arquivo.

### 14.5 Depois de criar: conferir a estrutura

```powershell
tree /f app
```

Tem que aparecer (pastas `__pycache__` também podem aparecer, é normal):

```
app
│   admin.py
│   apps.py
│   forms.py
│   models.py
│   tests.py
│   urls.py
│   views.py
│   __init__.py
├───management
│   │   __init__.py
│   └───commands
│           carregar_kit.py
│           __init__.py
├───migrations
│       __init__.py
├───static
│   ├───css
│   │       estilo.css
│   └───js
│           app.js
└───templates
        403.html
        base.html
        dashboard.html
        login.html
        ocorrencia.html
        ocorrencias.html
        produto_form.html
        produtos.html
```

### 14.6 Cuidados ao digitar o código

- **Python usa os espaços do começo da linha (indentação)** para saber o que está dentro de quê. Use sempre **4 espaços** por nível. Um espaço a mais ou a menos dá `IndentationError`.
- O VS Code ajuda: selecione linhas e aperte `Tab` para recuar ou `Shift + Tab` para voltar.
- Aspas, parênteses, colchetes e chaves **sempre fecham**: `( )`, `[ ]`, `{ }`, `" "`.
- Letras maiúsculas e minúsculas fazem diferença: `Produto` é diferente de `produto`.
- No HTML do Django, `{% ... %}` e `{{ ... }}` precisam ser digitados exatamente assim, com o espaço dentro.

### 14.7 Como ler uma mensagem de erro

Quando der erro, o terminal (ou a página amarela do Django no navegador) mostra várias linhas. Faça assim:

1. Leia a **última linha**: ela diz o tipo do erro. Exemplo: `NameError: name 'Produto' is not defined`.
2. Procure a linha com `File "...\app\..."` mais perto do fim: ela diz **o arquivo e o número da linha** do seu código.
3. Abra esse arquivo nessa linha (`Ctrl + G` no VS Code e digite o número).
4. Compare com o código deste documento, letra por letra.

| Erro | Quase sempre é |
|---|---|
| `IndentationError` | Espaços errados no começo da linha |
| `SyntaxError` | Faltou fechar aspas, parêntese ou dois-pontos `:` |
| `NameError` | Nome digitado errado ou faltou o `import` |
| `AttributeError` | Nome de campo ou método digitado errado |
| `TemplateSyntaxError` | `{% %}` digitado errado ou faltou `{% endif %}` / `{% endfor %}` |

---

## 15. README do projeto

O `README.md` é a **página de apresentação** do projeto. É o que aparece primeiro no GitHub, e a banca confere se ele tem **a dor, as decisões técnicas e como executar**.

### 15.1 Como escrever

1. Abra o arquivo `README.md` na raiz do projeto (crie se não existir).
2. Copie o modelo da seção 15.2 inteiro e cole.
3. Troque tudo o que está entre `<` e `>` pelas suas informações. Apague os `<` e `>`.
4. Salve com `Ctrl + S`.
5. Para ver como fica: clique com o botão direito na aba do arquivo → **Open Preview** (ou `Ctrl + Shift + V`).

Regras do formato Markdown (`.md`) usadas no modelo:

| Escreva | Vira |
|---|---|
| `# Título` | Título grande |
| `## Seção` | Título de seção |
| `**texto**` | **negrito** |
| `- item` | Lista com marcador |
| `1. item` | Lista numerada |
| `[texto](https://link)` | Link |
| `` `codigo` `` | Código no meio do texto |
| Linhas com barras verticais, como no modelo | Tabela |

### 15.2 Modelo pronto para copiar

````markdown
# Conferi+ Grassi

Sistema web para o Supermercado Grassi registrar e medir os erros de código de hortifruti no caixa.

> Autor: <seu nome> · <sua escola ou unidade> · <mês e ano>

## A dor

<Explique com suas palavras, em 3 a 5 linhas. Exemplo:>
As operadoras de caixa confundem frutas e legumes parecidos, como mamão papaia e formosa,
e passam o código errado. O estoque não fecha e ninguém sabe quanto isso custa.
O sistema registra cada erro, calcula o prejuízo em reais e mostra ao gestor
quais produtos mais confundem, para saber onde treinar a equipe.

## Funcionalidades

| Tela | Operador | Gestor |
|---|:-:|:-:|
| Login | sim | sim |
| Registrar ocorrência (com cálculo automático) | sim | sim |
| Produtos: cadastrar, editar, inativar | sim | sim |
| Lista geral de ocorrências | não (403) | sim |
| Dashboard: top 5 e custo total | não (403) | sim |

## Decisões técnicas

- **Stack:** Python <versão> + Django <versão> + SQLite + HTML + CSS + JavaScript.
- **Por que essa stack:** <exemplo: Django já traz login, senha com hash e proteção CSRF; SQLite não precisa instalar servidor de banco.>
- **Banco:** três tabelas: `usuarios`, `produtos` e `ocorrencias`. A ocorrência tem duas
  chaves estrangeiras para `produtos` (o correto e o lançado). Diagrama: [docs/modelo-er.md](docs/modelo-er.md).
- **Cálculo:** (preço correto − preço lançado) × quantidade, feito no servidor e gravado na ocorrência,
  porque o preço pode mudar depois.
- **Custo total:** <soma real ou em módulo, e por quê.>
- **Ranking:** contado no banco com GROUP BY pelo produto correto.
- **Perfis:** o operador é bloqueado no servidor (erro 403) no dashboard e na lista geral.
- **Senhas:** guardadas com hash, nunca em texto.
- **Celular:** abaixo de 700 px o menu vira botão e as tabelas viram cartões.
- **Pedido do cliente:** campo observação opcional na ocorrência.
- **Wireframe:** <link do Figma ou "foto em docs/wireframe.jpg">
- **O que ficou de fora:** <exemplo: filtro por data, gráfico e deploy, por falta de tempo.>

## Como executar

### Pré-requisitos

- Python <versão> ou mais novo
- Git

### Passo a passo (Windows / PowerShell)

1. Baixe o projeto:
   ```powershell
   git clone https://github.com/<seu-usuario>/<nome-do-repositorio>.git
   cd <nome-do-repositorio>
   ```
2. Crie e ative o ambiente virtual e instale as dependências:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Crie o banco e carregue os dados:
   ```powershell
   py manage.py migrate
   py manage.py carregar_kit --exemplos
   ```
4. Inicie o servidor:
   ```powershell
   py manage.py runserver
   ```
5. Acesse http://127.0.0.1:8000

### Usuários de teste

| Perfil | Usuário | Senha |
|---|---|---|
| Operador de Caixa | caixa01 | caixa01 |
| Gestor | gestor01 | gestor01 |

### Testes automáticos

```powershell
py manage.py test app
```

## Estrutura de pastas

```
config/            configurações do Django
app/
  models.py        tabelas do banco
  forms.py         formulários e validações
  views.py         lógica das telas
  urls.py          endereços
  templates/       páginas HTML
  static/          CSS e JavaScript
  management/      comando que carrega o kit
media/imagens/     imagens dos produtos
kit/dados.json     dados do kit
docs/              diagrama ER
```
````

> Dentro do modelo há blocos de código com três crases (```` ``` ````). Copie como está: no GitHub eles aparecem como caixas de código.

### 15.3 Checklist do README

- [ ] Tem a **dor** escrita com suas palavras
- [ ] Tem as **decisões técnicas** (stack, banco, cálculo, perfis)
- [ ] Tem o **link do wireframe** e do **diagrama ER**
- [ ] Tem o **passo a passo para executar** e os **usuários de teste**
- [ ] Não sobrou nenhum `<` `>` do modelo
- [ ] Você testou os comandos do "Como executar" numa pasta nova

---

## 16. GitHub do zero

### 16.1 Criar a conta

1. Acesse https://github.com/signup
2. Digite seu e-mail, crie uma senha e um nome de usuário (ele aparece no link dos seus projetos, por exemplo `github.com/seu-usuario`).
3. Confirme o código que chega no e-mail.
4. Pode escolher o plano **Free**.

### 16.2 Configurar o Git no computador (uma vez só)

Diga ao Git quem você é. Use o **mesmo e-mail da conta do GitHub**, assim os commits aparecem no seu perfil:

```powershell
git config --global user.name "Seu Nome"
git config --global user.email "seu-email@exemplo.com"
git config --global init.defaultBranch main
```

Conferir:

```powershell
git config --global --list
```

### 16.3 Entender as palavras

| Palavra | Significado |
|---|---|
| **repositório** | A pasta do projeto controlada pelo Git |
| **commit** | Uma "foto" do projeto em um momento, com uma mensagem |
| **branch** | Uma linha de commits. Usamos só a `main` |
| **remote / origin** | O endereço do repositório no GitHub |
| **push** | Enviar seus commits para o GitHub |
| **pull** | Trazer do GitHub o que mudou lá |
| **clone** | Baixar um repositório do GitHub pela primeira vez |

### 16.4 Preparar o projeto local

Dentro da pasta do projeto, com o `.gitignore` já criado (seção 10.1):

```powershell
git init
git add .
git status
```

O `git status` lista o que vai entrar no commit. **Confira que NÃO aparecem** `.venv/`, `db.sqlite3` nem `__pycache__/`. Se aparecerem, o `.gitignore` está errado ou não foi salvo.

```powershell
git commit -m "chore: estrutura do projeto Django"
```

### 16.5 Criar o repositório no site

1. Entre em https://github.com/new (logado).
2. **Repository name:** por exemplo `conferi-grassi`.
3. **Public** (todos veem) ou **Private** (só você).
4. Deixe **desligado**: Add a README, Add .gitignore (None) e Add license (None).
   O repositório precisa nascer **vazio**, porque o seu README e o seu `.gitignore` já estão no computador.
5. Clique em **Create repository**.
6. Copie o endereço que aparece, terminado em `.git`.

### 16.6 Primeiro envio

Troque o endereço pelo seu:

```powershell
git remote add origin https://github.com/seu-usuario/conferi-grassi.git
git push -u origin main
```

Na **primeira vez**, abre uma janela do GitHub pedindo login:

1. Clique em **Sign in with your browser**.
2. O navegador abre: entre na sua conta e clique no botão verde **Authorize** (autorizar).
3. Volte ao PowerShell: o envio continua sozinho.

O Windows guarda esse login. Nos próximos envios não pede de novo.

### 16.7 Conferir no site

Abra `https://github.com/seu-usuario/conferi-grassi` e veja se:

- os arquivos e pastas estão lá;
- o README aparece embaixo da lista de arquivos;
- **não** tem `.venv` nem `db.sqlite3`;
- em **commits** (ícone de relógio, acima da lista) aparecem os seus commits.

### 16.8 Enviar mudanças no dia a dia

Sempre que terminar uma parte:

```powershell
git status
git add .
git commit -m "feat: o que você fez"
git push
```

Comandos úteis:

| Comando | Para quê |
|---|---|
| `git status` | Ver o que mudou e ainda não foi para commit |
| `git log --oneline` | Ver a lista de commits |
| `git diff` | Ver exatamente o que mudou nos arquivos |
| `git pull` | Trazer o que mudou no GitHub (se editou pelo site) |

### 16.9 Mensagens de commit

Comece com o tipo e diga **o que mudou**:

| Tipo | Quando usar | Exemplo |
|---|---|---|
| `feat:` | Função nova | `feat: cadastro de produtos com validação` |
| `fix:` | Correção de erro | `fix: cálculo com quantidade decimal` |
| `style:` | Visual / CSS | `style: tabela em cartões no celular` |
| `docs:` | Documentação | `docs: README com passo a passo` |
| `test:` | Testes | `test: casos do cálculo` |
| `chore:` | Configuração | `chore: estrutura do projeto` |

Faça **vários commits pequenos** ao longo do trabalho, não um único no final.

### 16.10 Erros comuns no GitHub

| Mensagem | O que fazer |
|---|---|
| `error: remote origin already exists` | Já ligou antes. Para trocar o endereço: `git remote set-url origin https://github.com/seu-usuario/repo.git` |
| `error: src refspec main does not match any` | Ainda não tem commit. Rode `git add .` e `git commit -m "..."` antes do push |
| `! [rejected] ... (fetch first)` | O GitHub tem algo que você não tem (por exemplo, criou com README). Rode `git pull --rebase origin main` e depois `git push` |
| `Permission denied` ou `403` | Entrou com outra conta. Abra **Gerenciador de Credenciais do Windows** → **Credenciais do Windows** → remova as de `git:https://github.com` e faça o push de novo |
| `Author identity unknown` | Faltou a seção 16.2 (`git config --global user.name` e `user.email`) |
| Subiu `.venv` ou `db.sqlite3` sem querer | Coloque no `.gitignore` e rode `git rm -r --cached .venv db.sqlite3`, depois commit e push |

### 16.11 Baixar o projeto em outro computador

```powershell
git clone https://github.com/seu-usuario/conferi-grassi.git
cd conferi-grassi
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py carregar_kit --exemplos
py manage.py runserver
```

> As imagens do kit precisam estar no repositório. No `.gitignore` deste documento só `media/uploads/` é ignorado, então `media/imagens/` vai junto no commit.

---

## 17. Copiar e colar no VS Code

Todo o código deste documento foi testado **copiando e colando** do jeito abaixo: um projeto novo montado só com ele roda, carrega o kit e passa nos testes. Para dar certo com você também:

### 17.1 O jeito certo de copiar

1. Abra este arquivo no VS Code e aperte `Ctrl + Shift + V` (pré-visualização). Fica mais fácil de ler.
2. Passe o mouse em cima de uma caixa de código: aparece um **botão de copiar** no canto. Ele copia **só o código**, sem as linhas de três crases (```` ``` ````).
3. Se copiar pelo texto cru (sem a pré-visualização), **não pegue** as linhas com ```` ``` ```` do começo e do fim.

### 17.2 O jeito certo de colar

| Situação | Faça assim |
|---|---|
| Arquivo novo (vazio) | Abra, clique dentro e `Ctrl + V` |
| Arquivo que o Django já criou (`models.py`, `views.py`, `tests.py`, `config/urls.py`) | `Ctrl + A` (seleciona tudo), `Delete`, depois `Ctrl + V` |
| `config/settings.py` | **Não cole o arquivo inteiro.** Faça só as 4 mudanças da seção 5.5 |
| Depois de colar | `Ctrl + S` para salvar. Ponto branco na aba = não salvo |

### 17.3 Depois de colar, confira

- **Linhas sublinhadas em vermelho** no VS Code indicam erro de digitação ou de cópia. Passe o mouse em cima para ver o motivo.
- **Indentação:** se o código colou "andando para a direita", selecione tudo (`Ctrl + A`) e aperte `Shift + Tab` até o começo das linhas ficar igual ao deste documento. No Python isso é obrigatório.
- **Rode o servidor** depois de cada parte (`py manage.py runserver`) e abra a tela que você acabou de fazer. Se der erro, veja a seção 14.7.

### 17.4 Configurações do VS Code que podem atrapalhar

Se você instalou extensões de formatação (como Prettier), elas podem "arrumar" os templates do Django e estragar os `{% %}`. Para evitar:

1. `Ctrl + ,` (abre as Configurações).
2. Pesquise **Format On Save** e deixe **desmarcado**.
3. Pesquise **Format On Paste** e deixe **desmarcado**.

### 17.5 Ordem segura

Siga as seções **na ordem** (5 → 6 → 7 → 8 → 9). O ponto mais importante: **não rode `migrate` antes de colar o `models.py`** (seção 6.1), porque o Django precisa do `Usuario` antes de criar as tabelas. Se isso acontecer, veja a linha `InconsistentMigrationHistory` na seção 11.

---

## 18. Pedido de mudança: campo observação

Faça esta parte **por último**, com o sistema todo pronto e funcionando.

**O pedido do cliente:** "Quero poder escrever uma **observação opcional** em cada ocorrência, e ver essa observação na **listagem**."

São **5 passos**, em 4 arquivos e uma migração. Siga na ordem.

### 18.1 Banco: `app/models.py`

Dentro da classe `Ocorrencia`, logo **abaixo** da linha do `usuario`, acrescente **uma linha**:

```python
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT)
    observacao = models.CharField("observação", max_length=200, blank=True, default="")
```

(A primeira linha já existe; só a segunda é nova.)

| Parte | Significado |
|---|---|
| `CharField(max_length=200)` | Texto de até 200 caracteres |
| `"observação"` | Nome que aparece no formulário |
| `blank=True` | É **opcional**: pode registrar sem preencher |
| `default=""` | As ocorrências antigas ficam com a observação vazia |

### 18.2 Migração (criar a coluna no banco)

Mudou o `models.py`, tem que migrar:

```powershell
py manage.py makemigrations app
py manage.py migrate
```

Tem que aparecer `+ Add field observacao to ocorrencia` e depois `Applying app.0002_... OK`.
As ocorrências que já existiam **continuam lá**, com a observação vazia.

### 18.3 Formulário: `app/forms.py`

Na classe `OcorrenciaForm`, acrescente `"observacao"` na lista de campos:

```python
        fields = ["produto_correto", "produto_errado", "quantidade", "observacao"]
```

Pronto: o campo já aparece na tela **Nova ocorrência**, porque ela usa `{{ form.as_p }}`.

### 18.4 Listagem: `app/templates/ocorrencias.html`

Três mudanças neste arquivo:

**1)** No cabeçalho da tabela, acrescente a coluna no final:

```html
    <tr><th>Data</th><th>Correto</th><th>Lançado</th><th>Qtd.</th><th>Diferença</th><th>Operador</th><th>Observação</th></tr>
```

**2)** Nas linhas, **abaixo** da `<td>` do Operador, acrescente:

```html
      <td data-rotulo="Operador">{{ o.usuario.username }}</td>
      <td data-rotulo="Observação">{{ o.observacao|default:"-" }}</td>
```

(A primeira linha já existe; só a segunda é nova.) O `|default:"-"` mostra um traço quando a observação está vazia. O `data-rotulo` mantém o **responsivo** funcionando no celular.

**3)** Agora a tabela tem 7 colunas. Troque o `colspan` da linha vazia de 6 para **7**:

```html
    <tr><td colspan="7">Nenhuma ocorrência.</td></tr>
```

### 18.5 (Opcional) Mostrar também em "Minhas últimas ocorrências": `app/templates/ocorrencia.html`

No cabeçalho:

```html
  <thead><tr><th>Data</th><th>Correto</th><th>Lançado</th><th>Qtd.</th><th>Diferença</th><th>Observação</th></tr></thead>
```

Abaixo da `<td>` da Diferença:

```html
      <td data-rotulo="Diferença">R$ {{ o.diferenca|floatformat:2 }}</td>
      <td data-rotulo="Observação">{{ o.observacao|default:"-" }}</td>
```

E o `colspan` da linha vazia de 5 para **6**:

```html
    <tr><td colspan="6">Nenhuma ocorrência ainda.</td></tr>
```

### 18.6 Atualizar o diagrama ER

O diagrama tem que bater com o banco. Acrescente `observacao` na tabela **OCORRENCIAS**:

- Na tabela de atributos: `| observacao | texto (200) | opcional |`
- No desenho: uma linha `| observacao |` abaixo de `data_hora`
- No Mermaid (`docs/modelo-er.md`): `string observacao` abaixo de `int usuario_id FK`
- No modelo lógico: `..., *usuario_id*, observacao)`

### 18.7 Teste automático: `app/tests.py`

Dentro da classe `SistemaTest`, no **final**, acrescente:

```python
    def test_observacao(self):
        self.entrar("caixa01", "caixa01")
        self.client.post("/ocorrencias/nova/", {
            "produto_correto": Produto.objects.get(codigo="1040").pk,
            "produto_errado": Produto.objects.get(codigo="1041").pk,
            "quantidade": "3",
            "observacao": "Cliente avisou no caixa",
        })
        self.registrar("1021", "1020", "4")  # sem observação
        self.assertEqual(Ocorrencia.objects.count(), 2)
        self.client.post("/sair/")
        self.entrar("gestor01", "gestor01")
        resposta = self.client.get("/ocorrencias/")
        self.assertContains(resposta, "Cliente avisou no caixa")
```

Rode:

```powershell
py manage.py test app
```

Tem que dar **OK** em todos (agora são 6).

### 18.8 Teste manual

| # | Faça isto | Tem que acontecer |
|---|---|---|
| 1 | Registrar ocorrência **com** observação | Salva normalmente |
| 2 | Registrar ocorrência **sem** observação | Salva normalmente (é opcional) |
| 3 | Gestor abre **Ocorrências** | A observação aparece; onde não tem, aparece `-` |
| 4 | Abrir a listagem no celular (390 px) | Aparece "Observação" no cartão, sem rolagem para o lado |
| 5 | Dashboard e produtos | Continuam funcionando como antes |

### 18.9 Commit

```powershell
git add .
git commit -m "feat: observação opcional na ocorrência (pedido do cliente)"
git push
```

### 18.10 Como explicar no pitch

"O cliente pediu uma observação opcional. Acrescentei o campo `observacao` no modelo com `blank=True` para ser opcional, criei a migração, coloquei o campo no formulário e a coluna na listagem. Testei com e sem observação, e o resto do sistema continuou funcionando."

---

## 19. GitHub com uma conta criada para você (outro computador)

Use esta seção quando estiver em **um computador que não é seu** e com uma **conta do GitHub que outra pessoa criou para você**. Nesse caso você não tem acesso à sua conta principal, e o computador pode ter o login de **outra pessoa** salvo.

O objetivo é que **todos os commits e o envio saiam na conta que te deram**, e não na conta de outra pessoa.

### 19.1 O que pedir antes de começar

Anote num papel:

| Item | Exemplo |
|---|---|
| Usuário da conta | `aluno-grassi-07` |
| Senha da conta | (a que te passaram) |
| E-mail da conta | `aluno07@escola.com` |
| Endereço do repositório, se já criaram um | `https://github.com/aluno-grassi-07/conferi-grassi` |

Se não souberem o e-mail, siga a seção 19.3: dá para usar um e-mail especial do próprio GitHub.

### 19.2 Entrar no site com a conta fornecida

1. Abra o navegador. Se possível, use uma **janela anônima** (`Ctrl + Shift + N` no Chrome/Edge), assim não mistura com outra conta.
2. Acesse https://github.com/login e entre com o usuário e a senha que te deram.
3. Se pedir código de verificação, ele vai para o e-mail da conta. Peça a quem criou a conta.
4. Clique na sua foto (canto superior direito) e confira se o **nome de usuário** é o que te deram.

### 19.3 Descobrir o e-mail para os commits

1. No site, clique na foto → **Settings** → no menu da esquerda, **Emails**.
2. Use o e-mail que aparece ali **ou** o e-mail especial do GitHub, que aparece no texto da opção "Keep my email addresses private". Ele tem este formato:
   ```
   12345678+aluno-grassi-07@users.noreply.github.com
   ```
   Commits com esse e-mail também aparecem na conta, sem mostrar o e-mail real.

### 19.4 Ver se o computador já tem login de outra pessoa

No PowerShell:

```powershell
git credential-manager github list
```

- **Não mostrou nada:** ótimo, não tem login salvo. Vá para a 19.5.
- **Mostrou o nome de outra conta:** tire esse login (troque `nome-que-apareceu` pelo nome mostrado):

```powershell
git credential-manager github logout nome-que-apareceu
```

Outro jeito de ver e apagar os logins salvos no Windows:

```powershell
cmdkey /list:git:https://github.com
cmdkey /delete:git:https://github.com
```

Ou pela tela: menu Iniciar → **Gerenciador de Credenciais** → **Credenciais do Windows** → apague as que começam com `git:https://github.com`.

> Se não tiver permissão para apagar, não tem problema: siga em frente e, na hora do login (19.8), escolha a conta certa.

### 19.5 Configurar seu nome e e-mail SÓ neste projeto

Em computador compartilhado, configure **dentro da pasta do projeto** (sem `--global`). Assim você não muda o Git de outras pessoas.

```powershell
cd C:\Users\Aluno\Desktop\conferi-na-mao
git init -b main
git config user.name "Seu Nome"
git config user.email "e-mail-da-19.3"
```

Conferir (tem que aparecer **o seu** nome e e-mail):

```powershell
git config user.name
git config user.email
```

> Se já tinha rodado `git init` antes, não tem problema rodar de novo: ele não apaga nada.

### 19.6 Repositório: dois casos

**Caso A: o repositório ainda não existe (você vai criar)**

1. No site (logado na conta fornecida): https://github.com/new
2. Nome `conferi-grassi`, **Public** ou **Private** (o que pedirem), e **sem** README, sem .gitignore e sem licença.
3. **Create repository** → copie o endereço terminado em `.git`.

**Caso B: já criaram o repositório para você**

Abra o endereço no navegador e veja se ele está **vazio** (mostra a página "Quick setup").

- **Está vazio:** use o endereço normalmente na 19.7.
- **Já tem arquivos** (README, por exemplo): é mais fácil **baixar primeiro** e trabalhar dentro dele. Faça isso **antes** de criar o projeto Django:

```powershell
cd C:\Users\Aluno\Desktop
git clone https://github.com/USUARIO/REPOSITORIO.git conferi-na-mao
cd conferi-na-mao
git config user.name "Seu Nome"
git config user.email "e-mail-da-19.3"
```

Depois siga a seção 5 normalmente **dentro dessa pasta**: criar o `.venv`, o `django-admin startproject config .` e o resto. O `README.md` que já veio você só edita (seção 15). Nesse caso **pule** o `git remote add` da 19.7, porque o `clone` já fez essa ligação.

### 19.7 Primeiro commit e ligação com o GitHub

```powershell
git add .
git status
```

Confira que **não** aparecem `.venv/` nem `db.sqlite3` (precisa do `.gitignore` da seção 10.1).

```powershell
git commit -m "chore: estrutura do projeto Django"
git remote add origin https://github.com/USUARIO/REPOSITORIO.git
git remote -v
```

O `git remote -v` tem que mostrar o endereço **da conta fornecida**.

### 19.8 Primeiro envio (login)

```powershell
git push -u origin main
```

Abre a janela **"Connect to GitHub"**:

1. Clique em **Sign in with your browser**.
2. No navegador, **confira o nome da conta** que aparece. Se for de outra pessoa, clique em "Switch account"/"Use a different account" e entre com a conta fornecida.
3. Clique no botão verde **Authorize**.
4. Volte ao PowerShell: o envio termina sozinho.

**Se o navegador não abrir ou o login pelo navegador for bloqueado**, use um **token** no lugar da senha:

1. No site: foto → **Settings** → **Developer settings** (último item da esquerda) → **Personal access tokens** → **Tokens (classic)** → **Generate new token (classic)**.
2. **Note:** `prova`. **Expiration:** 7 days. Marque a caixa **repo**.
3. **Generate token** e copie o código (começa com `ghp_`). Ele só aparece **uma vez**.
4. Na janela do Git, escolha **Token** e cole. Se a janela não aparecer e o terminal pedir **Username** e **Password**: no Username digite o usuário da conta e no Password **cole o token**. A senha normal **não funciona** aqui.

### 19.9 Conferir que foi para a conta certa

```powershell
git credential-manager github list
git log --oneline -3
```

- O primeiro comando tem que mostrar **a conta fornecida**.
- No site, abra o repositório → **commits**: os commits aparecem com a foto e o nome da conta fornecida.
- Se o commit aparece **sem foto** ou com nome cinza, o e-mail da 19.5 não é da conta. Corrija e os **próximos** commits saem certos:

```powershell
git config user.email "e-mail-certo"
```

### 19.10 No dia a dia (igual à seção 16.8)

```powershell
git add .
git commit -m "feat: o que você fez"
git push
```

### 19.11 Ao terminar (computador compartilhado)

Para não deixar a sua conta salva para a próxima pessoa:

```powershell
git credential-manager github logout USUARIO-DA-CONTA
```

E saia da conta no navegador (foto → **Sign out**). Se criou token, apague em **Settings → Developer settings → Personal access tokens**.

> Só faça isso **depois** do último `git push`, e confira no site que está tudo lá.

### 19.12 Erros comuns com conta fornecida

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Permission to USUARIO/REPO.git denied to outra-pessoa` ou `403` | O computador usou o login de outra pessoa | 19.4 (logout) e `git push` de novo |
| `Repository not found` | Endereço errado, ou a conta logada não tem acesso | Confira com `git remote -v`; para trocar: `git remote set-url origin ENDERECO-CERTO` |
| `Support for password authentication was removed` | Digitou a senha no lugar do token | Use o token da 19.8 |
| `! [rejected] main -> main (fetch first)` | O repositório já tinha arquivos | `git pull --rebase origin main` e depois `git push` |
| `CONFLICT (add/add): Merge conflict in README.md` | Os dois lados têm README | Abra o README, apague as linhas `<<<<<<<`, `=======` e `>>>>>>>`, deixe o texto certo, salve e rode `git add README.md` e `git rebase --continue` |
| `fatal: not a git repository` | Está fora da pasta do projeto | `cd` para a pasta do projeto |

---

## 20. Dúvidas frequentes

### 20.1 O que são `{% ... %}` e `{{ ... }}` nos arquivos HTML?

São **comandos do Django** dentro do HTML. Eles são lidos **no servidor**, antes de a página ir para o navegador. O navegador nunca vê esses comandos, só o HTML que eles geram.

| Forma | Para quê | Exemplo |
|---|---|---|
| `{% ... %}` | **Fazer** algo (comando) | `{% if %}`, `{% for %}`, `{% extends %}` |
| `{{ ... }}` | **Mostrar** um valor | `{{ user.username }}` mostra `caixa01` |

**`{% extends "base.html" %}`: "use a base.html como molde"**
O topo, o menu e o CSS ficam só na `base.html`. Ela tem um espaço reservado, `{% block conteudo %}{% endblock %}`, e cada tela preenche esse espaço:

```html
{% extends "base.html" %}
{% block conteudo %}
  <h1>Produtos</h1>
{% endblock %}
```

O `extends` precisa ser **a primeira linha** do arquivo.

**`{% load static %}`: "ative o comando de arquivos estáticos"**
Depois dele, `{% static 'css/estilo.css' %}` vira o endereço certo do arquivo (`/static/css/estilo.css`). Sem o `load static`, o `{% static %}` dá erro.

**`{% if user.is_authenticated %} ... {% endif %}`: "só mostre se estiver logado"**
É o `if` (se) da programação. Na tela de login ninguém entrou ainda, então o menu não aparece. O mesmo comando esconde o Dashboard do operador: `{% if user.eh_gestor %}`. Todo `{% if %}` precisa de `{% endif %}`, todo `{% for %}` de `{% endfor %}` e todo `{% block %}` de `{% endblock %}`.

**`{% csrf_token %}`: "proteção do formulário"**
Vai **dentro de todo `<form method="post">`**. O Django coloca ali um código secreto escondido e confere esse código quando o formulário volta. Isso impede que outro site envie formulários se passando por você (ataque CSRF). Sem ele aparece **"CSRF verification failed" (403)**. Formulário `method="get"`, como o de busca, não precisa.

**Outros comandos que aparecem no projeto:**

| Comando | O que faz |
|---|---|
| `{% for p in produtos %} ... {% endfor %}` | Repete o trecho para cada produto |
| `{% empty %}` | Dentro do `for`: o que mostrar se a lista estiver vazia |
| `{% url 'produtos' %}` | Gera o endereço pelo nome definido no `urls.py` |
| `{{ p.nome }}` | Mostra o nome do produto |
| `{{ p.preco\|floatformat:2 }}` | O `\|` aplica um **filtro**: mostra com 2 casas (`10,00`) |
| `{{ o.data_hora\|date:"d/m/Y H:i" }}` | Formata a data (`02/12/2026 15:10`) |
| `{{ form.as_p }}` | Desenha todos os campos do formulário, com as mensagens de erro |

### 20.2 Apareceu `SyntaxError: invalid syntax` ao digitar `py manage.py ...`

Você está **dentro do Python**, e não no PowerShell. Isso acontece depois de rodar `py manage.py shell` (seção 6.4). Olhe o começo da linha:

| Começo da linha | Onde você está | O que digitar |
|---|---|---|
| `(.venv) PS C:\...>` | PowerShell, com o ambiente ativado | `py manage.py runserver`, `py manage.py migrate`, `git ...` |
| `PS C:\...>` (sem `(.venv)`) | PowerShell sem o ambiente | Primeiro `.\.venv\Scripts\Activate.ps1` |
| `>>>` | Dentro do Python | Só código Python, como `Produto.objects.count()` |

Para sair do Python, digite `exit()` e aperte `Enter`. Se não funcionar, aperte `Ctrl + Z` e `Enter`.

### 20.3 Apareceu `(InteractiveConsole)` e um texto sobre "VS Code Native REPL"

É **normal**: é a abertura do shell do Django, e o `py manage.py shell` funcionou. A linha "Ctrl click to launch VS Code Native REPL" é só uma sugestão do VS Code; pode ignorar. Logo abaixo aparece o `>>>`, onde você digita os comandos da seção 6.4, um por vez:

```python
from app.models import Produto, Ocorrencia, Usuario
Produto.objects.count()
Produto.objects.filter(status="ativo").count()
Usuario.objects.get(username="caixa01").password
Ocorrencia.objects.count()
exit()
```

| Comando | Resultado esperado |
|---|---|
| `from app.models import ...` | Não mostra nada (é normal) |
| `Produto.objects.count()` | `20` |
| `Produto.objects.filter(status="ativo").count()` | `19` |
| `Usuario.objects.get(username="caixa01").password` | Texto começando com `'pbkdf2_sha256$` (é o hash) |
| `Ocorrencia.objects.count()` | `13` (ou `0` se rodou o `carregar_kit` sem `--exemplos`) |

### 20.4 Para que serve o arquivo `__init__.py`?

Ele diz ao Python que a pasta é um **pacote**, uma pasta de código que pode ser lida e importada. O arquivo pode ficar **vazio**: o que importa é ele existir.

O Django procura comandos em `app/management/commands/`, e precisa "entrar" em cada pasta do caminho:

```
app/
  management/
    __init__.py      ← "management é um pacote"
    commands/
      __init__.py    ← "commands é um pacote"
      carregar_kit.py
```

Se faltar um deles, aparece `Unknown command: 'carregar_kit'`.

Os outros (`app/__init__.py`, `config/__init__.py`, `app/migrations/__init__.py`) são criados sozinhos pelo Django. Os únicos que você cria à mão são os dois da pasta `management` (seção 5.3 ou 14.3). Não apague e não escreva nada neles.
