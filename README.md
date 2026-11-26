# Conferi+ Grassi

Sistema web para o Supermercado Grassi registrar e medir os erros de código de hortifruti no caixa.
Projeto de estudo baseado no tema da 1ª Seletiva Estadual de Desenvolvimento Web e Mobile, feito em **Python + Django + SQLite + HTML + CSS + JavaScript**.

## A dor

As operadoras de caixa confundem frutas e legumes parecidos (mamão papaia e formosa, maçã Fuji e Gala) e passam o código errado. O estoque não fecha, a contagem custa caro e ninguém sabe quanto isso custa nem quais produtos mais confundem. O sistema registra cada erro, calcula o impacto em reais e mostra ao gestor onde treinar a equipe.

## Funcionalidades

| Tela | Operador | Gestor |
|---|:-:|:-:|
| Login (usuário e senha, sem cadastro de usuário) | ✓ | ✓ |
| Nova ocorrência, com os dois produtos lado a lado e prévia do cálculo | ✓ | ✓ |
| Produtos: listar, buscar, cadastrar, editar, enviar imagem, inativar/ativar | ✓ | ✓ |
| Ocorrências: listagem geral com filtro por período e produto | 403 | ✓ |
| Dashboard: top 5, pares mais trocados, custo total (real e em módulo), gráfico por dia | 403 | ✓ |

## Decisões técnicas

- **Stack:** Python 3.12+ com Django 5.2/6.x, SQLite, templates do Django, CSS próprio e JavaScript puro. Sem CDN: roda offline.
- **Modelagem:** `usuarios`, `produtos` e `ocorrencias`. A ocorrência tem **duas FKs para produtos** (correto e lançado) e uma para o usuário. Ver [docs/modelo-er.md](docs/modelo-er.md).
- **Cálculo:** `(preço correto − preço lançado) × quantidade`, feito no servidor com `Decimal` e gravado na ocorrência junto com os preços do dia ([app/calculo.py](app/calculo.py)). Positivo: a loja deixou de receber; negativo: o cliente pagou a mais. Quantidade em unidades ou kg (até 3 casas, vírgula ou ponto).
- **Custo total:** o dashboard mostra a **soma real** (perdas e cobranças a mais se compensam: é o efeito no caixa) e, ao lado, a **soma em módulo** (o tamanho total do erro).
- **Ranking:** `GROUP BY` no produto correto (o que a operadora não reconheceu), desempate pelo custo. Também mostra os pares mais trocados.
- **Perfis:** o bloqueio é no servidor, com o decorador `somente_gestor` ([app/permissoes.py](app/permissoes.py)). O Operador recebe **403** ao digitar a URL do dashboard ou da listagem geral; o menu também esconde os links.
- **Senhas:** hash **bcrypt** gerado pelo comando de carga (`caixa01` e `gestor01`). Nunca há senha em texto no banco.
- **Segurança:** CSRF em todos os formulários, ORM (sem SQL montado à mão), saída escapada pelos templates, logout por POST, upload limitado a PNG/JPG/WEBP de até 2 MB.
- **Pedido de mudança (quinta):** campo **observação** opcional na ocorrência, visível nas listagens.
- **Celular:** abaixo de 800 px o menu vira barra superior com botão, e as tabelas viram cartões (sem rolagem horizontal).
- **JavaScript:** só melhora o uso (prévia do cálculo, imagens dos produtos, busca instantânea, prévia de upload, confirmação de inativar, menu). Toda regra é conferida de novo no servidor.

## Estrutura

```
manage.py
config/                 settings, urls, wsgi
app/
  models.py             Usuario, Produto, Ocorrencia (+ restrições)
  calculo.py            regra do custo e leitura da quantidade
  permissoes.py         controle de acesso por perfil
  forms.py, views.py, urls.py
  templatetags/formatos.py   R$, quantidade, imagem
  templates/app/        telas
  management/commands/carregar_kit.py
  migrations/
public/
  css/estilo.css  js/app.js  imagens/ (kit)  uploads/ (enviadas)
database/
  kit/dados.json        dados do kit
  sqlite/               banco SQLite (gerado)
docs/modelo-er.md       diagrama ER
tests/test_sistema.py   25 testes com os casos do gabarito
```

## Como executar (Windows / PowerShell)

1. Pré-requisito: Python 3.12 ou mais novo (`py --version`).
2. Na pasta do projeto, crie o ambiente e instale as dependências:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Crie o banco e carregue os dados do kit (`--exemplos` adiciona 13 ocorrências para o dashboard):
   ```powershell
   python manage.py migrate
   python manage.py carregar_kit --exemplos
   ```
4. Inicie o servidor:
   ```powershell
   python manage.py runserver
   ```
5. Acesse http://127.0.0.1:8000

Para rodar os testes: `python manage.py test tests`.

Para zerar o banco: apague `database/sqlite/conferi_grassi.sqlite3` e repita o passo 3.

### Usuários de teste

| Perfil | Usuário | Senha |
|---|---|---|
| Operador de Caixa | caixa01 | caixa01 |
| Gestor | gestor01 | gestor01 |

## Conferência rápida (valores esperados)

| Caso | Resultado |
|---|---|
| Correto 1040 Mamão papaia × lançado 1041 Mamão formosa, qtd 3 | R$ 12,00 |
| Correto 1011 Banana-nanica × lançado 1010 Banana-prata, qtd 2 | − R$ 3,00 |
| Correto 1040 × 1041, qtd 1,5 kg | R$ 6,00 |
| Dados de exemplo (13 ocorrências) | Soma real R$ 88,01 · em módulo R$ 94,01 · 1º Mamão papaia (4×) |

## O que ficou de fora

Deploy, PWA, exportação para planilha e cadastro de usuários pela tela (os usuários vêm do kit).
