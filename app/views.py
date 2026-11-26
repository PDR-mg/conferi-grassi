from datetime import datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.db.models.functions import Abs
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .forms import LoginForm, OcorrenciaForm, ProdutoForm
from .models import Ocorrencia, Produto
from .permissoes import qualquer_perfil, somente_gestor


# ---------------------------------------------------------------- acesso
@require_http_methods(["GET", "POST"])
def entrar(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.usuario)
        destino = request.GET.get("next", "")
        if destino.startswith("/") and not destino.startswith("//"):
            return redirect(destino)
        return redirect("inicio")
    return render(request, "app/login.html", {"form": form})


@require_POST
def sair(request):
    logout(request)
    messages.info(request, "Você saiu do sistema.")
    return redirect("login")


@qualquer_perfil
def inicio(request):
    return redirect("dashboard" if request.user.eh_gestor else "ocorrencia_nova")


def acesso_negado(request, exception=None):
    return render(request, "app/erro.html", {
        "codigo": 403,
        "titulo": "Acesso negado",
        "mensagem": "Seu perfil não tem permissão para abrir esta página.",
    }, status=403)


def nao_encontrado(request, exception=None):
    return render(request, "app/erro.html", {
        "codigo": 404,
        "titulo": "Página não encontrada",
        "mensagem": "O endereço digitado não existe.",
    }, status=404)


# ---------------------------------------------------------------- produtos
@qualquer_perfil
def produtos(request):
    lista = Produto.objects.all()
    status = request.GET.get("status", "")
    categoria = request.GET.get("categoria", "")
    busca = request.GET.get("q", "").strip()
    if status in ("ativo", "inativo"):
        lista = lista.filter(status=status)
    if categoria in dict(Produto.CATEGORIAS):
        lista = lista.filter(categoria=categoria)
    if busca:
        lista = lista.filter(Q(nome__icontains=busca) | Q(codigo__startswith=busca))
    totais = Produto.objects.aggregate(
        total=Count("id"), ativos=Count("id", filter=Q(status="ativo"))
    )
    return render(request, "app/produtos.html", {
        "produtos": lista,
        "totais": totais,
        "filtro": {"status": status, "categoria": categoria, "q": busca},
        "categorias": Produto.CATEGORIAS,
    })


@qualquer_perfil
@require_http_methods(["GET", "POST"])
def produto_form(request, pk=None):
    produto = get_object_or_404(Produto, pk=pk) if pk else None
    form = ProdutoForm(request.POST or None, request.FILES or None, instance=produto)
    if request.method == "POST" and form.is_valid():
        salvo = form.save()
        acao = "atualizado" if produto else "cadastrado"
        messages.success(request, f"Produto {salvo.codigo} · {salvo.nome} {acao} com sucesso.")
        return redirect("produtos")
    return render(request, "app/produto_form.html", {"form": form, "produto": produto})


@qualquer_perfil
@require_POST
def produto_status(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    produto.status = Produto.INATIVO if produto.ativo else Produto.ATIVO
    produto.save(update_fields=["status"])
    texto = "ativado" if produto.ativo else "inativado"
    messages.success(request, f"Produto {produto.codigo} · {produto.nome} {texto}.")
    voltar = request.POST.get("voltar", "")
    if voltar.startswith("/produtos/"):
        return redirect(voltar)
    return redirect("produtos")


# ---------------------------------------------------------------- ocorrências
@qualquer_perfil
@require_http_methods(["GET", "POST"])
def ocorrencia_nova(request):
    form = OcorrenciaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ocorrencia = form.save(commit=False)
        ocorrencia.usuario = request.user  # operador vem da sessão, não do formulário
        ocorrencia.save()
        messages.success(
            request,
            f"Ocorrência registrada: {ocorrencia.produto_correto.nome} × "
            f"{ocorrencia.produto_errado.nome}.",
        )
        return redirect("ocorrencia_nova")
    produtos_ativos = Produto.objects.filter(status=Produto.ATIVO).order_by("codigo")
    recentes = (
        Ocorrencia.objects.filter(usuario=request.user)
        .select_related("produto_correto", "produto_errado")[:8]
    )
    return render(request, "app/ocorrencia.html", {
        "form": form,
        "produtos": produtos_ativos,
        "recentes": recentes,
    })


def _periodo(request):
    """Lê ?de=AAAA-MM-DD&ate=AAAA-MM-DD e devolve (inicio, fim, textos) no fuso local."""
    tz = timezone.get_current_timezone()
    de_txt, ate_txt = request.GET.get("de", ""), request.GET.get("ate", "")
    inicio = fim = None
    try:
        if de_txt:
            inicio = timezone.make_aware(
                datetime.combine(datetime.strptime(de_txt, "%Y-%m-%d").date(), time.min), tz
            )
        if ate_txt:
            fim = timezone.make_aware(
                datetime.combine(datetime.strptime(ate_txt, "%Y-%m-%d").date(), time.min), tz
            ) + timedelta(days=1)
    except ValueError:
        inicio = fim = None
        de_txt = ate_txt = ""
    return inicio, fim, de_txt, ate_txt


def _filtrar_periodo(qs, inicio, fim):
    if inicio:
        qs = qs.filter(data_hora__gte=inicio)
    if fim:
        qs = qs.filter(data_hora__lt=fim)
    return qs


@somente_gestor
def ocorrencias(request):
    inicio, fim, de_txt, ate_txt = _periodo(request)
    lista = _filtrar_periodo(
        Ocorrencia.objects.select_related("produto_correto", "produto_errado", "usuario"),
        inicio, fim,
    )
    produto = request.GET.get("produto", "")
    if produto.isdigit():
        lista = lista.filter(Q(produto_correto_id=produto) | Q(produto_errado_id=produto))
    resumo = lista.aggregate(total=Sum("diferenca"), qtd=Count("id"))
    pagina = Paginator(lista, 20).get_page(request.GET.get("pagina"))
    filtros = request.GET.copy()
    filtros.pop("pagina", None)
    return render(request, "app/ocorrencias.html", {
        "pagina": pagina,
        "resumo": resumo,
        "produtos": Produto.objects.order_by("codigo"),
        "filtro": {"de": de_txt, "ate": ate_txt, "produto": produto},
        "query_filtros": filtros.urlencode(),
    })


@somente_gestor
def dashboard(request):
    inicio, fim, de_txt, ate_txt = _periodo(request)
    base = _filtrar_periodo(Ocorrencia.objects.all(), inicio, fim)

    # Ranking calculado no banco (GROUP BY produto correto): os produtos que a
    # operadora mais deixa de reconhecer no caixa.
    ranking = list(
        base.values("produto_correto__codigo", "produto_correto__nome", "produto_correto__imagem")
        .annotate(vezes=Count("id"), custo=Sum("diferenca"))
        .order_by("-vezes", "-custo", "produto_correto__codigo")[:5]
    )
    maior = ranking[0]["vezes"] if ranking else 1
    for item in ranking:
        item["largura"] = round(item["vezes"] * 100 / maior)

    pares = (
        base.values(
            "produto_correto__nome", "produto_errado__nome",
            "produto_correto__codigo", "produto_errado__codigo",
        )
        .annotate(vezes=Count("id"), custo=Sum("diferenca"))
        .order_by("-vezes", "-custo")[:5]
    )

    totais = base.aggregate(
        soma_real=Sum("diferenca"),
        soma_modulo=Sum(Abs("diferenca")),
        perdas=Sum("diferenca", filter=Q(diferenca__gt=0)),
        a_mais=Sum("diferenca", filter=Q(diferenca__lt=0)),
        quantidade=Count("id"),
    )

    # Ocorrências por dia (últimos 7 dias com registro no período).
    por_dia = {}
    for data_hora in base.values_list("data_hora", flat=True):
        dia = timezone.localtime(data_hora).date()
        por_dia[dia] = por_dia.get(dia, 0) + 1
    dias = sorted(por_dia.items())[-7:]
    maior_dia = max((n for _, n in dias), default=1)
    serie = [{"dia": d, "vezes": n, "altura": round(n * 100 / maior_dia)} for d, n in dias]

    return render(request, "app/dashboard.html", {
        "ranking": ranking,
        "pares": pares,
        "totais": totais,
        "serie": serie,
        "filtro": {"de": de_txt, "ate": ate_txt},
        "ultimas": base.select_related("produto_correto", "produto_errado", "usuario")[:5],
    })

