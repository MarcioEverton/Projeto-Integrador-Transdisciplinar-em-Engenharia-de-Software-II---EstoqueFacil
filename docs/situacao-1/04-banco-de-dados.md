# Situação 1 · Projeto de banco de dados

**SGBD escolhido:** MySQL 8. É gratuito, muito usado no mercado e oferecido sem custo pela hospedagem PythonAnywhere. No desenvolvimento local usamos SQLite. Como o acesso é feito pelo ORM SQLAlchemy, o mesmo código funciona nos dois.

## 1. Projeto conceitual (modelo entidade-relacionamento)

```mermaid
erDiagram
    USUARIO ||--o{ MOVIMENTACAO : "registra"
    CATEGORIA ||--o{ PRODUTO : "classifica"
    PRODUTO ||--o{ MOVIMENTACAO : "sofre"

    USUARIO {
        string nome
        string email
        string senha
    }
    CATEGORIA {
        string nome
        string descricao
    }
    PRODUTO {
        string codigo
        string nome
        string descricao
        decimal preco
        int quantidade
        int estoque_minimo
    }
    MOVIMENTACAO {
        string tipo
        int quantidade
        string observacao
        datetime data_hora
    }
```

**Cardinalidades:**
- Uma categoria classifica zero ou muitos produtos. Cada produto pertence a exatamente uma categoria.
- Um produto sofre zero ou muitas movimentações. Cada movimentação se refere a exatamente um produto.
- Um usuário registra zero ou muitas movimentações. Cada movimentação é registrada por exatamente um usuário.

## 2. Projeto lógico normalizado

```mermaid
erDiagram
    usuarios ||--o{ movimentacoes : "usuario_id"
    categorias ||--o{ produtos : "categoria_id"
    produtos ||--o{ movimentacoes : "produto_id"

    usuarios {
        INT id PK
        VARCHAR nome
        VARCHAR email UK
        VARCHAR senha_hash
        DATETIME criado_em
    }
    categorias {
        INT id PK
        VARCHAR nome UK
        VARCHAR descricao
    }
    produtos {
        INT id PK
        VARCHAR codigo UK
        VARCHAR nome
        TEXT descricao
        DECIMAL preco
        INT quantidade
        INT estoque_minimo
        INT categoria_id FK
        VARCHAR texto_busca
        DATETIME criado_em
        DATETIME atualizado_em
    }
    movimentacoes {
        INT id PK
        VARCHAR tipo
        INT quantidade
        VARCHAR observacao
        DATETIME data_hora
        INT produto_id FK
        INT usuario_id FK
    }
```

Em notação textual:

- **usuarios** (<u>id</u>, nome, email, senha_hash, criado_em)
- **categorias** (<u>id</u>, nome, descricao)
- **produtos** (<u>id</u>, codigo, nome, descricao, preco, quantidade, estoque_minimo, *categoria_id*, texto_busca, criado_em, atualizado_em)
  - *categoria_id* referencia categorias(id)
- **movimentacoes** (<u>id</u>, tipo, quantidade, observacao, data_hora, *produto_id*, *usuario_id*)
  - *produto_id* referencia produtos(id)
  - *usuario_id* referencia usuarios(id)

### Verificação das formas normais

- **1FN.** Todos os atributos são atômicos. Não há listas nem grupos repetidos em uma coluna.
- **2FN.** Todas as tabelas têm chave primária simples, o `id`. Por isso não existe dependência parcial.
- **3FN.** Não há dependência transitiva entre atributos não chave. O nome da categoria fica só em `categorias`, e `produtos` guarda apenas `categoria_id`. O nome do responsável fica só em `usuarios`.

**Decisões de desnormalização controlada:**
- `produtos.quantidade` poderia ser calculada somando as movimentações. Ela é guardada por desempenho, para que o painel e a listagem não precisem somar todo o histórico. A consistência é garantida porque o saldo só é alterado dentro do `EstoqueService`, na mesma transação que grava a movimentação. Os testes automatizados verificam isso.
- `produtos.texto_busca` é derivada do nome e do código. Ela existe para permitir busca e ordem alfabética sem depender dos acentos, em qualquer SGBD, e é atualizada automaticamente antes de cada inserção ou alteração.

## 3. Projeto físico

O script completo para MySQL está em [`database/schema_mysql.sql`](../../database/schema_mysql.sql). Ele inclui chaves primárias, chaves estrangeiras, restrições `CHECK`, índices únicos e índices de busca.

## 4. Dicionário de dados

### Tabela `usuarios`

| Coluna | Tipo | Nulo | Chave | Descrição |
|---|---|---|---|---|
| id | INT AUTO_INCREMENT | Não | PK | Identificador do usuário. |
| nome | VARCHAR(100) | Não | | Nome completo, com mínimo de 3 caracteres. |
| email | VARCHAR(120) | Não | UK | E-mail de login, gravado em minúsculas. |
| senha_hash | VARCHAR(255) | Não | | Hash scrypt da senha. A senha em texto puro nunca é gravada. |
| criado_em | DATETIME | Não | | Data e hora do cadastro, em UTC. |

### Tabela `categorias`

| Coluna | Tipo | Nulo | Chave | Descrição |
|---|---|---|---|---|
| id | INT AUTO_INCREMENT | Não | PK | Identificador da categoria. |
| nome | VARCHAR(60) | Não | UK | Nome da categoria, único sem diferenciar maiúsculas. |
| descricao | VARCHAR(255) | Sim | | Descrição opcional. |

### Tabela `produtos`

| Coluna | Tipo | Nulo | Chave | Descrição |
|---|---|---|---|---|
| id | INT AUTO_INCREMENT | Não | PK | Identificador do produto. |
| codigo | VARCHAR(30) | Não | UK | Código interno ou SKU, em maiúsculas e sem espaços. Ex.: BEB-001. |
| nome | VARCHAR(120) | Não | | Nome do produto. |
| descricao | TEXT | Sim | | Descrição opcional. |
| preco | DECIMAL(10,2) | Não | | Preço unitário em reais. CHECK: maior ou igual a 0. |
| quantidade | INT | Não | | Saldo atual em unidades. CHECK: maior ou igual a 0. Alterado só por movimentações. |
| estoque_minimo | INT | Não | | Quantidade que dispara o alerta de estoque baixo. CHECK: maior ou igual a 0. |
| categoria_id | INT | Não | FK | Categoria do produto. Referencia categorias.id. |
| texto_busca | VARCHAR(160) | Não | IDX | Nome e código sem acentos e em minúsculas, usado na busca e na ordenação. |
| criado_em | DATETIME | Não | | Data e hora do cadastro, em UTC. |
| atualizado_em | DATETIME | Não | | Data e hora da última alteração, em UTC. |

### Tabela `movimentacoes`

| Coluna | Tipo | Nulo | Chave | Descrição |
|---|---|---|---|---|
| id | INT AUTO_INCREMENT | Não | PK | Identificador da movimentação. |
| tipo | VARCHAR(7) | Não | | ENTRADA ou SAIDA. Garantido por CHECK. |
| quantidade | INT | Não | | Unidades movimentadas. CHECK: maior que 0. |
| observacao | VARCHAR(255) | Sim | | Motivo ou documento, como nota fiscal ou venda. |
| data_hora | DATETIME | Não | IDX | Momento do registro, em UTC. A tela exibe no horário de Brasília. |
| produto_id | INT | Não | FK | Produto movimentado. Referencia produtos.id. |
| usuario_id | INT | Não | FK | Usuário responsável. Referencia usuarios.id. |
