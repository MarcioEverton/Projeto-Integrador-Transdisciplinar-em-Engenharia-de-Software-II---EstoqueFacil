# Situação 1 · Modelagem UML

Os diagramas estão em [Mermaid](https://mermaid.js.org/). O GitHub desenha os diagramas automaticamente ao abrir este arquivo.

## 1. Diagrama de casos de uso

O Mermaid não possui um tipo próprio para casos de uso. Por isso, o diagrama segue a notação UML adaptada: atores à esquerda e casos de uso como elipses.

```mermaid
flowchart LR
    V(["👤 Visitante"])
    U(["👤 Usuário"])

    subgraph Sistema["Sistema EstoqueFácil"]
        UC01(["UC01 Criar conta"])
        UC02(["UC02 Fazer login"])
        UC03(["UC03 Sair do sistema"])
        UC04(["UC04 Manter categorias"])
        UC05(["UC05 Manter produtos"])
        UC06(["UC06 Buscar e filtrar produtos"])
        UC07(["UC07 Registrar entrada"])
        UC08(["UC08 Registrar saída"])
        UC09(["UC09 Consultar histórico"])
        UC10(["UC10 Visualizar painel"])
        UC11(["Validar estoque disponível"])
    end

    V --- UC01
    V --- UC02
    U --- UC03
    U --- UC04
    U --- UC05
    U --- UC06
    U --- UC07
    U --- UC08
    U --- UC09
    U --- UC10
    UC08 -. "«include»" .-> UC11
```

### Especificação do caso de uso principal: UC08 Registrar saída

| Item | Descrição |
|---|---|
| Ator | Usuário |
| Pré-condição | Usuário autenticado e pelo menos um produto cadastrado. |
| Pós-condição | Movimentação gravada e quantidade do produto reduzida. |
| Fluxo principal | 1. O usuário abre "Nova movimentação" e escolhe **Saída**. 2. O sistema lista os produtos com o estoque atual. 3. O usuário escolhe o produto, informa a quantidade e uma observação opcional. 4. O sistema valida os dados, executando UC11. 5. O sistema grava a movimentação, reduz o estoque e mostra a mensagem de sucesso com o novo saldo. |
| Fluxo alternativo A1 | No passo 4, se a quantidade for maior que o estoque, o sistema exibe "Estoque insuficiente" e não grava nada. |
| Fluxo alternativo A2 | No passo 4, se a quantidade for zero, negativa ou não numérica, o sistema exibe a mensagem de erro correspondente. |
| Fluxo alternativo A3 | No passo 5, se o novo saldo ficar menor ou igual ao mínimo, o sistema também exibe um alerta de estoque baixo. |

## 2. Diagrama de classes

```mermaid
classDiagram
    direction LR
    class Usuario {
        +int id
        +str nome
        +str email
        -str senha_hash
        +datetime criado_em
        +definir_senha(senha)
        +verificar_senha(senha) bool
    }
    class Categoria {
        +int id
        +str nome
        +str descricao
    }
    class Produto {
        +int id
        +str codigo
        +str nome
        +str descricao
        +Decimal preco
        +int quantidade
        +int estoque_minimo
        +str texto_busca
        +datetime criado_em
        +datetime atualizado_em
        +estoque_baixo() bool
        +valor_em_estoque() Decimal
        +atualizar_texto_busca()
    }
    class Movimentacao {
        +int id
        +str tipo
        +int quantidade
        +str observacao
        +datetime data_hora
        +eh_entrada() bool
    }
    class TipoMovimentacao {
        <<enumeration>>
        ENTRADA
        SAIDA
    }
    class EstoqueService {
        <<service>>
        +registrar_movimentacao(produto, usuario, tipo, quantidade, observacao) Movimentacao
        +excluir_categoria(categoria)
        +excluir_produto(produto)
        +resumo_do_painel() dict
    }

    Categoria "1" --> "0..*" Produto : classifica
    Produto "1" --> "0..*" Movimentacao : possui
    Usuario "1" --> "0..*" Movimentacao : registra
    Movimentacao ..> TipoMovimentacao
    EstoqueService ..> Produto
    EstoqueService ..> Movimentacao
```

## 3. Diagrama de sequência: registrar saída

```mermaid
sequenceDiagram
    actor U as Usuário
    participant V as View (form.html + app.js)
    participant C as MovimentacaoController
    participant S as EstoqueService
    participant M as Produto / Movimentacao
    participant BD as Banco de dados

    U->>V: Escolhe Saída, produto e quantidade
    V->>V: Valida no navegador (quantidade ≤ estoque)
    V->>C: POST /movimentacoes/nova
    C->>BD: Busca o produto pelo id
    BD-->>C: Produto
    C->>S: registrar_movimentacao(produto, usuário, "SAIDA", qtd)
    alt quantidade inválida ou maior que o estoque
        S-->>C: ErroDeNegocio("Estoque insuficiente...")
        C-->>V: Formulário com mensagem de erro (HTTP 400)
    else dados válidos
        S->>M: produto.quantidade -= qtd
        S->>M: cria Movimentacao
        S->>BD: COMMIT (mesma transação)
        S-->>C: Movimentacao
        C-->>V: Redireciona para o histórico com mensagem de sucesso
    end
    V-->>U: Exibe resultado
```

## 4. Diagrama de atividades: registrar movimentação

```mermaid
flowchart TD
    A([Início]) --> B[Usuário abre Nova movimentação]
    B --> C{Existe produto cadastrado?}
    C -- Não --> D[Redireciona para cadastro de produto] --> Z([Fim])
    C -- Sim --> E[Escolhe tipo, produto e quantidade]
    E --> F{Quantidade é inteiro > 0?}
    F -- Não --> G[Exibe erro de quantidade] --> E
    F -- Sim --> H{Tipo = Saída?}
    H -- Sim --> I{Quantidade ≤ estoque?}
    I -- Não --> J[Exibe Estoque insuficiente] --> E
    I -- Sim --> K[Subtrai do estoque]
    H -- Não --> L[Soma ao estoque]
    K --> M[Grava movimentação com usuário e data]
    L --> M
    M --> N{Estoque ≤ mínimo?}
    N -- Sim --> O[Exibe alerta de estoque baixo] --> P
    N -- Não --> P[Exibe mensagem de sucesso]
    P --> Z
```
