# Diagrama ER · Conferi+ Grassi

Bate com o banco montado pelas migrações do Django (`app/migrations/0001_initial.py`).
Para ver o SQL gerado: `py manage.py sqlmigrate app 0001`.

## Modelo conceitual

```mermaid
erDiagram
    USUARIOS ||--o{ OCORRENCIAS : registra
    PRODUTOS ||--o{ OCORRENCIAS : "é o produto correto"
    PRODUTOS ||--o{ OCORRENCIAS : "foi lançado por engano"
    USUARIOS {
        bigint id PK
        string login UK
        string nome
        string email
        string password "hash bcrypt"
        string perfil "operador | gestor"
        bool is_active
        datetime last_login
    }
    PRODUTOS {
        bigint id PK
        string codigo UK
        string nome
        string categoria "fruta | legume | verdura"
        decimal preco "maior que zero"
        string imagem
        string status "ativo | inativo"
    }
    OCORRENCIAS {
        bigint id PK
        bigint produto_correto_id FK
        bigint produto_errado_id FK
        decimal quantidade "maior que zero, unidades ou kg"
        decimal preco_correto "preço no dia"
        decimal preco_errado "preço no dia"
        decimal diferenca "calculada no servidor"
        datetime data_hora "automática"
        bigint usuario_id FK
        string observacao "opcional"
    }
```

## Modelo lógico

- **usuarios** (<u>id</u>, login, nome, email, password, perfil, is_active, last_login)
- **produtos** (<u>id</u>, codigo, nome, categoria, preco, imagem, status)
- **ocorrencias** (<u>id</u>, *produto_correto_id* → produtos, *produto_errado_id* → produtos,
  quantidade, preco_correto, preco_errado, diferenca, data_hora, *usuario_id* → usuarios, observacao)

## Restrições no banco

| Tabela | Restrição |
|---|---|
| usuarios | `login` único; `perfil IN ('operador','gestor')` |
| produtos | `codigo` único; `preco > 0`; `categoria IN (...)`; `status IN ('ativo','inativo')` |
| ocorrencias | `quantidade > 0`; `produto_correto_id <> produto_errado_id`; FKs com `ON DELETE PROTECT`; índice em `data_hora` |

## Decisões

1. **Duas chaves estrangeiras para `produtos`.** Cada erro envolve dois produtos: o que o cliente levou (correto) e o que foi passado no caixa (lançado).
2. **A diferença é gravada no registro**, junto com os dois preços do dia. Se o preço mudar depois, o custo daquela ocorrência continua o mesmo.
3. **Inativar em vez de apagar.** A FK é `PROTECT`: um produto com ocorrências não pode ser apagado. Inativo continua na listagem e some do registro de ocorrência.
4. **Data, hora e operador vêm do sistema** (`auto_now_add` e o usuário da sessão). O formulário não tem esses campos.
5. **Quantidade decimal (3 casas)** aceita unidades (3) ou kg (1,5).
