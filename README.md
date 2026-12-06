# 📦 EstoqueFácil

Sistema web de **controle de estoque para pequenos comércios**, desenvolvido para o **Projeto Integrador Transdisciplinar em Engenharia de Software II** (Cruzeiro do Sul Virtual).

O sistema cadastra produtos e categorias, registra entradas e saídas, impede estoque negativo, avisa quando um produto chega ao estoque mínimo e guarda o histórico de quem movimentou o quê e quando.

| | |
|---|---|
| **Sistema publicado** | [https://SEU_USUARIO.pythonanywhere.com](https://SEU_USUARIO.pythonanywhere.com) |
| **Usuário de demonstração** | `demo@estoquefacil.com`, senha `demo123` |
| **Vídeo de demonstração** | [link do vídeo] |
| **Autor(a)** | [seu nome], RGM [seu RGM] |

![Painel do sistema](docs/telas/01-painel.jpg)

Mais telas em [`docs/telas`](docs/telas): login, produtos, detalhe do produto, saída bloqueada por estoque insuficiente, histórico e categorias.

## Funcionalidades

- Cadastro de usuário, login e logout com senha criptografada.
- Cadastro, edição e exclusão de categorias e produtos.
- Busca por nome ou código, ignorando acentos, e filtros por categoria e estoque baixo.
- Registro de entradas e saídas com bloqueio de saída maior que o estoque.
- Alerta de estoque baixo no painel e após cada saída.
- Histórico de movimentações com responsável, data e filtros.
- Painel com indicadores: produtos, categorias, itens e valor em estoque.
- Interface responsiva que funciona no celular.

## Tecnologias

Python 3 · Flask 3 · SQLAlchemy 2 · Flask-Login · MySQL 8 / SQLite · HTML5 · CSS3 · JavaScript · pytest

Arquitetura **MVC**: `app/models` (Model), `app/templates` e `app/static` (View), `app/controllers` (Controller) e `app/services` (regras de negócio).

## Como rodar no seu computador

Pré-requisito: [Python 3.10 ou mais novo](https://www.python.org/downloads/).

**Jeito mais fácil (Windows):** dê dois cliques em `INICIAR.bat`. Ele prepara tudo, abre o navegador em http://localhost:5000 e já cria o login de teste `demo@estoquefacil.com` / `demo123`. Deixe a janela preta aberta enquanto usa o sistema e feche-a para desligar.

**Passo a passo manual:**

```bash
# 1. Entre na pasta do projeto
cd estoque-facil

# 2. Crie e ative um ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. (Opcional) Popule com dados de demonstração
flask --app run popular-banco

# 5. Rode o sistema
python run.py
```

Abra http://127.0.0.1:5000 no navegador.

## Como rodar os testes

```bash
pytest --cov=app
```

Resultado atual: **69 testes aprovados, 94% de cobertura de código.**

## Documentação

| Situação-problema | Documento |
|---|---|
| 1 · Planejamento | [Escopo e requisitos](docs/situacao-1/01-escopo-e-requisitos.md) |
| | [Modelagem UML: casos de uso, classes, sequência e atividades](docs/situacao-1/02-modelagem-uml.md) |
| | [IHC: telas, navegação e mensagens](docs/situacao-1/03-ihc-telas-e-mensagens.md) |
| | [Banco de dados: conceitual, lógico, físico e dicionário de dados](docs/situacao-1/04-banco-de-dados.md) |
| | [Script SQL do MySQL](database/schema_mysql.sql) |
| 2 · Desenvolvimento | [Arquitetura MVC e tecnologias](docs/situacao-2/01-arquitetura-mvc.md) |
| | [Manual de uso](docs/situacao-2/02-manual-de-uso.md) |
| | [Como publicar no PythonAnywhere](docs/situacao-2/03-publicacao-pythonanywhere.md) |
| 3 · Testes e validação | [Plano e relatório de testes](docs/situacao-3/01-plano-e-relatorio-de-testes.md) |
| | [Formulário de teste para os colegas](docs/situacao-3/02-formulario-de-teste.md) |
| | [Laudo de qualidade](docs/situacao-3/03-laudo-de-qualidade.md) |

## Estrutura

```
app/            código da aplicação (MVC)
tests/          testes automatizados
database/       script SQL
docs/           documentação das 3 situações-problema e capturas de tela
run.py          execução local
wsgi.py         execução em produção
```
