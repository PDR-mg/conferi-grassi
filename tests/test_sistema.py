"""Testes ponta a ponta com os casos do gabarito.

Rodar: py manage.py test tests
"""
import io
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app.calculo import calcular_diferenca, ler_quantidade
from app.models import Ocorrencia, Produto, Usuario

OPERADOR = ("caixa01", "caixa01")
GESTOR = ("gestor01", "gestor01")


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("carregar_kit", verbosity=0, stdout=io.StringIO())

    def entrar(self, credenciais):
        login, senha = credenciais
        return self.client.post(reverse("login"), {"usuario": login, "senha": senha})

    def p(self, codigo):
        return Produto.objects.get(codigo=codigo)

    def registrar(self, correto, errado, qtd, obs=""):
        return self.client.post(reverse("ocorrencia_nova"), {
            "produto_correto": self.p(correto).pk,
            "produto_errado": self.p(errado).pk,
            "quantidade": qtd,
            "observacao": obs,
        })


class CalculoTest(TestCase):
    def test_formula(self):
        self.assertEqual(calcular_diferenca("10.00", "6.00", "3"), Decimal("12.00"))
        self.assertEqual(calcular_diferenca("5.99", "7.49", "2"), Decimal("-3.00"))
        self.assertEqual(calcular_diferenca("10.00", "6.00", "1.5"), Decimal("6.00"))

    def test_ler_quantidade(self):
        self.assertEqual(ler_quantidade("1,5"), Decimal("1.5"))
        self.assertEqual(ler_quantidade("3"), Decimal("3"))
        for invalida in ("0", "", "-1", "abc", "1,2345", "1,5kg"):
            self.assertIsNone(ler_quantidade(invalida), invalida)


class KitTest(Base):
    def test_req1_dados_do_kit(self):
        self.assertEqual(Produto.objects.count(), 20)
        self.assertEqual(Produto.objects.filter(status="ativo").count(), 19)
        self.assertEqual(self.p("1051").status, "inativo")
        self.assertFalse(Produto.objects.filter(imagem="").exists())

    def test_req3_senha_com_hash(self):
        for u in Usuario.objects.all():
            self.assertTrue(u.password.startswith("bcrypt$$2"), u.password[:10])
            self.assertNotEqual(u.password, "caixa01")
            self.assertNotEqual(u.password, "gestor01")


class LoginTest(Base):
    def test_senha_errada(self):
        r = self.client.post(reverse("login"), {"usuario": OPERADOR[0], "senha": "errada"})
        self.assertContains(r, "Usuário ou senha incorretos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_redireciona_por_perfil(self):
        self.assertRedirects(self.entrar(OPERADOR), reverse("inicio"), target_status_code=302)
        self.assertRedirects(self.client.get(reverse("inicio")), reverse("ocorrencia_nova"))
        self.client.post(reverse("sair"))
        self.entrar(GESTOR)
        self.assertRedirects(self.client.get(reverse("inicio")), reverse("dashboard"))

    def test_sem_login_vai_para_login(self):
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 302)
        self.assertIn(reverse("login"), r["Location"])


class PermissaoTest(Base):
    def test_req3_operador_bloqueado_no_servidor(self):
        self.entrar(OPERADOR)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("ocorrencias")).status_code, 403)
        r = self.client.get(reverse("ocorrencia_nova"))
        self.assertNotContains(r, 'href="/dashboard/"')

    def test_gestor_acessa_tudo(self):
        self.entrar(GESTOR)
        for nome in ("dashboard", "ocorrencias", "ocorrencia_nova", "produtos", "produto_novo"):
            self.assertEqual(self.client.get(reverse(nome)).status_code, 200, nome)


class ProdutoTest(Base):
    def dados(self, **extra):
        d = {"codigo": "4010", "nome": "Abobrinha", "categoria": "legume", "preco": "4,50", "status": "ativo"}
        d.update(extra)
        return d

    def test_req3_operador_cadastra_edita_inativa(self):
        self.entrar(OPERADOR)
        r = self.client.post(reverse("produto_novo"), self.dados())
        self.assertRedirects(r, reverse("produtos"))
        novo = self.p("4010")
        self.assertEqual(novo.preco, Decimal("4.50"))
        self.client.post(reverse("produto_editar", args=[novo.pk]), self.dados(preco="5,25"))
        novo.refresh_from_db()
        self.assertEqual(novo.preco, Decimal("5.25"))
        self.client.post(reverse("produto_status", args=[novo.pk]))
        novo.refresh_from_db()
        self.assertEqual(novo.status, "inativo")

    def test_req2_codigo_repetido(self):
        self.entrar(GESTOR)
        r = self.client.post(reverse("produto_novo"), self.dados(codigo="1040"))
        self.assertContains(r, "Já existe um produto com este código.")
        self.assertEqual(Produto.objects.count(), 20)

    def test_req2_preco_zero_ou_negativo(self):
        self.entrar(GESTOR)
        for preco in ("0", "0,00", "-3"):
            r = self.client.post(reverse("produto_novo"), self.dados(preco=preco))
            self.assertContains(r, "O preço deve ser maior que zero.")
        self.assertEqual(Produto.objects.count(), 20)

    def test_req2_edicao_aparece_na_listagem(self):
        self.entrar(GESTOR)
        mamao = self.p("1040")
        r = self.client.post(reverse("produto_editar", args=[mamao.pk]), {
            "codigo": "1040", "nome": "Mamão papaia", "categoria": "fruta", "preco": "10,50", "status": "ativo",
        })
        self.assertRedirects(r, reverse("produtos"))
        self.assertContains(self.client.get(reverse("produtos")), "R$ 10,50")
        mamao.refresh_from_db()
        self.assertEqual(mamao.imagem.name, "imagens/1040-mamao-papaia.svg")  # imagem mantida

    def test_req2_inativo_continua_listado_e_some_do_operador(self):
        self.entrar(GESTOR)
        r = self.client.get(reverse("produtos"))
        self.assertContains(r, "Limão-siciliano")
        self.client.post(reverse("sair"))
        self.entrar(OPERADOR)
        r = self.client.get(reverse("ocorrencia_nova"))
        self.assertNotContains(r, "Limão-siciliano")
        r = self.registrar("1051", "1050", "1")
        self.assertContains(r, "Produto inválido ou inativo.")


class OcorrenciaTest(Base):
    def setUp(self):
        self.entrar(OPERADOR)

    def ultima(self):
        return Ocorrencia.objects.order_by("-id").first()

    def test_req4_calculo_principal(self):
        self.assertRedirects(self.registrar("1040", "1041", "3"), reverse("ocorrencia_nova"))
        o = self.ultima()
        self.assertEqual(o.diferenca, Decimal("12.00"))
        self.assertEqual(o.usuario.login, OPERADOR[0])
        self.assertIsNotNone(o.data_hora)

    def test_req4_diferenca_negativa(self):
        self.registrar("1011", "1010", "2")
        self.assertEqual(self.ultima().diferenca, Decimal("-3.00"))

    def test_req4_quantidade_em_kg(self):
        self.registrar("1040", "1041", "1,5")
        self.assertEqual(self.ultima().diferenca, Decimal("6.00"))

    def test_outros_pares_do_gabarito(self):
        for correto, errado, qtd, esperado in [
            ("1021", "1020", "4", "8.00"), ("2010", "2011", "5", "10.00"), ("2031", "2030", "2", "6.00"),
        ]:
            self.registrar(correto, errado, qtd)
            self.assertEqual(self.ultima().diferenca, Decimal(esperado))

    def test_req4_validacoes(self):
        r = self.registrar("1040", "1040", "3")
        self.assertContains(r, "O produto lançado deve ser diferente do correto.")
        r = self.registrar("1040", "1041", "0")
        self.assertContains(r, "Informe uma quantidade maior que zero")
        self.assertEqual(Ocorrencia.objects.count(), 0)

    def test_operador_nao_escolhe_usuario_nem_diferenca(self):
        gestor = Usuario.objects.get(login=GESTOR[0])
        self.client.post(reverse("ocorrencia_nova"), {
            "produto_correto": self.p("1040").pk, "produto_errado": self.p("1041").pk,
            "quantidade": "3", "usuario": gestor.pk, "diferenca": "999",
        })
        o = self.ultima()
        self.assertEqual(o.usuario.login, OPERADOR[0])
        self.assertEqual(o.diferenca, Decimal("12.00"))

    def test_preco_muda_depois_e_custo_fica(self):
        self.registrar("1040", "1041", "3")
        Produto.objects.filter(codigo="1040").update(preco=Decimal("20.00"))
        self.assertEqual(self.ultima().diferenca, Decimal("12.00"))

    def test_pedido_de_quinta_observacao(self):
        self.registrar("1040", "1041", "3", obs="Cliente avisou no caixa")
        self.registrar("1021", "1020", "4")
        self.assertEqual(self.ultima().observacao, "")
        self.client.post(reverse("sair"))
        self.entrar(GESTOR)
        r = self.client.get(reverse("ocorrencias"))
        self.assertContains(r, "Cliente avisou no caixa")

    def test_req5_mais_recente_primeiro(self):
        self.registrar("1040", "1041", "3")
        self.registrar("2031", "2030", "2")
        self.client.post(reverse("sair"))
        self.entrar(GESTOR)
        html = self.client.get(reverse("ocorrencias")).content.decode()
        html = html[html.index("<tbody>"):]
        self.assertLess(html.index("Cebola roxa"), html.index("Mamão papaia"))


class DashboardTest(Base):
    def test_req6_tres_casos_soma_real_e_modulo(self):
        self.entrar(OPERADOR)
        self.registrar("1040", "1041", "3")
        self.registrar("1011", "1010", "2")
        self.registrar("1040", "1041", "1,5")
        self.client.post(reverse("sair"))
        self.entrar(GESTOR)
        r = self.client.get(reverse("dashboard"))
        self.assertContains(r, "R$ 15,00")  # 12 − 3 + 6
        self.assertContains(r, "R$ 21,00")  # 12 + 3 + 6

    def test_req6_dados_de_exemplo(self):
        call_command("carregar_kit", exemplos=True, verbosity=0, stdout=io.StringIO())
        self.entrar(GESTOR)
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.context["totais"]["quantidade"], 13)
        self.assertEqual(Decimal(r.context["totais"]["soma_real"]).quantize(Decimal("0.01")), Decimal("88.01"))
        self.assertEqual(Decimal(r.context["totais"]["soma_modulo"]).quantize(Decimal("0.01")), Decimal("94.01"))
        primeiro = r.context["ranking"][0]
        self.assertEqual(primeiro["produto_correto__nome"], "Mamão papaia")
        self.assertEqual(primeiro["vezes"], 4)
        self.assertLessEqual(len(r.context["ranking"]), 5)
        self.assertContains(r, "R$ 88,01")

    def test_exemplos_no_passado_e_nova_ocorrencia_no_topo(self):
        call_command("carregar_kit", exemplos=True, verbosity=0, stdout=io.StringIO())
        agora = timezone.now()
        self.assertFalse(Ocorrencia.objects.filter(data_hora__gt=agora).exists())
        self.entrar(OPERADOR)
        self.client.post(reverse("ocorrencia_nova"), {
            "produto_correto": Produto.objects.get(codigo="2031").pk,
            "produto_errado": Produto.objects.get(codigo="2030").pk,
            "quantidade": "7",
        })
        nova = Ocorrencia.objects.get(quantidade=Decimal("7"))
        r = self.client.get(reverse("ocorrencia_nova"))
        self.assertEqual(r.context["recentes"][0], nova)
        self.client.post(reverse("sair"))
        self.entrar(GESTOR)
        r = self.client.get(reverse("ocorrencias"))
        self.assertEqual(r.context["pagina"][0], nova)

