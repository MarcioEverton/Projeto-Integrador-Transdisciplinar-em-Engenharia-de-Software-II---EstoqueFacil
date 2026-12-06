# Situação 2 · Arquitetura e codificação

## Tecnologias

| Camada | Tecnologia | Por quê |
|---|---|---|
| Linguagem do back-end | Python 3 | Uma das linguagens sugeridas pelo enunciado. Tem sintaxe simples e é muito usada no mercado. |
| Framework web | Flask 3 | Leve e muito usado. Permite organizar o código em MVC com Blueprints. |
| ORM | SQLAlchemy 2 (Flask-SQLAlchemy) | Mapeia as classes para tabelas e funciona com SQLite e MySQL. |
| Autenticação | Flask-Login + Werkzeug | Controle de sessão e hash seguro de senha (scrypt). |
| Banco de dados | MySQL 8 em produção, SQLite no desenvolvimento | SGBDs populares, gratuitos e de fácil manutenção. |
| Front-end | HTML5, CSS3 e JavaScript puro | Sem dependências externas. Templates gerados com Jinja2. |
| Testes | pytest + pytest-cov | Equivalente ao JUnit para Python, com relatório de cobertura. |
| Hospedagem | PythonAnywhere (plano gratuito) | Suporta Flask e oferece MySQL grátis. |
| Modo de codificação | Tradicional | Todo o código foi escrito à mão, sem ferramentas low-code. |

## Padrão MVC

```mermaid
flowchart LR
    N[Navegador] -- requisição HTTP --> C
    subgraph Flask
        C[Controller<br/>app/controllers] --> S[Services<br/>regras de negócio]
        S --> M[Model<br/>app/models]
        C --> V[View<br/>app/templates + static]
    end
    M <--> BD[(MySQL / SQLite)]
    V -- HTML --> N
```

| Camada | Pasta | Responsabilidade |
|---|---|---|
| **Model** | `app/models/` | Classes `Usuario`, `Categoria`, `Produto` e `Movimentacao` mapeadas para tabelas. Contêm atributos e comportamentos simples, como `estoque_baixo` e `verificar_senha`. |
| **View** | `app/templates/`, `app/static/` | Páginas HTML com Jinja2, estilos CSS e validação em JavaScript. Não contêm regra de negócio. |
| **Controller** | `app/controllers/` | Um Blueprint por área: auth, painel, categorias, produtos e movimentações. Recebe a requisição, chama o serviço e escolhe a view. |
| Serviços | `app/services/` | Regras de negócio, como a saída não poder exceder o estoque, e validações dos formulários. Ficam separadas para serem testadas sem depender da web. |

## Estrutura de pastas

```
estoque-facil/
├── app/
│   ├── __init__.py          # create_app(): monta a aplicação
│   ├── config.py            # configurações de desenvolvimento, teste e produção
│   ├── extensions.py        # instâncias do SQLAlchemy e do LoginManager
│   ├── security.py          # proteção CSRF
│   ├── seed.py              # comando "popular-banco" com dados de exemplo
│   ├── utils.py             # datas, moeda e texto sem acento
│   ├── models/              # MODEL
│   ├── controllers/         # CONTROLLER
│   ├── services/            # regras de negócio e validação
│   ├── templates/           # VIEW (HTML)
│   └── static/              # VIEW (CSS e JS)
├── tests/                   # testes automatizados (pytest)
├── database/schema_mysql.sql
├── docs/                    # documentação das 3 situações-problema
├── run.py                   # roda localmente
├── wsgi.py                  # entrada para o servidor de produção
└── requirements.txt
```

## Tratamento de erros

- **Erros de regra de negócio** levantam `ErroDeNegocio`. O controller captura e mostra a mensagem ao usuário. Nada é gravado nesse caso.
- **Erros de validação** de formulário retornam HTTP 400. O formulário volta com os dados digitados e a lista de erros.
- **Erros HTTP** 400, 403, 404 e 500 têm páginas próprias e amigáveis. O erro 500 desfaz a transação pendente e registra o erro no log.
- **Restrições no banco** com CHECK, UNIQUE e FOREIGN KEY são uma segunda barreira caso alguma validação da aplicação falhe.
- **Validação no navegador** pelo `app.js` dá retorno imediato. A validação definitiva sempre acontece no servidor.

## Segurança

- Senhas com hash scrypt, que nunca são gravadas nem exibidas.
- Todas as rotas internas exigem login com `@login_required`.
- Token CSRF em todos os formulários POST.
- Proteção contra *open redirect* no parâmetro `next` do login.
- Consultas feitas pelo ORM, com parâmetros, o que evita SQL injection.
- O Jinja2 escapa automaticamente o HTML, o que evita XSS.
- A chave secreta e a URL do banco vêm de variáveis de ambiente em produção.
