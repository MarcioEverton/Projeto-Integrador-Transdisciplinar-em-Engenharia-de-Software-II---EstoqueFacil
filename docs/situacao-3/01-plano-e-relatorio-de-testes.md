# Situação 3 · Plano e relatório de testes

O sistema foi testado em três níveis:

1. **Testes automatizados de unidade:** regras de negócio, validações e modelos isolados.
2. **Testes automatizados de integração:** requisições HTTP reais passando por controller, service, model e banco.
3. **Testes manuais de aceitação:** feitos por 5 colegas, conforme o formulário da pasta `situacao-3`.

## 1. Verificação: testes automatizados

**Ferramenta:** pytest com pytest-cov, o equivalente em Python ao JUnit.
**Como rodar:**

```bash
pip install -r requirements.txt
pytest --cov=app
```

### Resultado da última execução

| Métrica | Resultado |
|---|---|
| Testes executados | 69 (eram 64 antes dos testes de aceitação) |
| Aprovados | 69 |
| Reprovados | 0 |
| Cobertura de código | 94% |

### O que cada arquivo testa

| Arquivo | Tipo | Quantidade | O que verifica |
|---|---|---|---|
| `tests/test_modelos.py` | Unidade | 3 | Hash de senha, regra de estoque baixo e cálculo do valor em estoque. |
| `tests/test_estoque_service.py` | Unidade | 18 | Entradas, saídas, bloqueio de saída maior que o estoque, limite máximo de estoque, quantidades inválidas, exclusões proibidas e resumo do painel. |
| `tests/test_validacao.py` | Unidade | 19 | Formatos de preço brasileiros, campos obrigatórios, limites numéricos, código duplicado, categoria duplicada e cadastro de usuário. |
| `tests/test_rotas.py` | Integração | 29 | Login e cadastro, rotas protegidas, CRUD completo, busca sem acento, ordem alfabética, filtros, rótulos do painel no celular, páginas de erro, CSRF e abertura de todas as telas. |

## 2. Validação: casos de teste manuais

Roteiro para os testadores. O resultado esperado é o comportamento correto do sistema.

| ID | Requisito | Passos | Resultado esperado |
|---|---|---|---|
| CT01 | RF01 | Criar conta com nome, e-mail e senha de 6 ou mais caracteres. | Mensagem "Conta criada com sucesso". |
| CT02 | RF01 | Criar conta com senhas diferentes. | Erro "As senhas não conferem." e a conta não é criada. |
| CT03 | RF02 | Entrar com senha errada. | Erro "E-mail ou senha incorretos". |
| CT04 | RF02 | Acessar `/produtos/` sem estar logado. | Redireciona para o login. |
| CT05 | RF03 | Criar a categoria "Teste" e depois tentar criar "teste". | A segunda é recusada por duplicidade. |
| CT06 | RF04 | Cadastrar produto com preço `5,90`. | Produto criado com preço R$ 5,90 e estoque 0. |
| CT07 | RF04 | Cadastrar produto com código já existente. | Erro "Já existe um produto com este código". |
| CT08 | RF05 | Buscar "agua" sem acento. | Aparecem "Água Mineral" e "Água Sanitária". |
| CT09 | RF06/RF07 | Registrar entrada de 10 unidades. | Estoque aumenta 10 e a movimentação aparece no histórico. |
| CT10 | RF06/RN01 | Registrar saída maior que o estoque. | Operação bloqueada com "Estoque insuficiente". |
| CT11 | RN04 | Fazer saída até ficar abaixo do mínimo. | Aviso amarelo de estoque baixo e produto aparece no painel. |
| CT12 | RN06 | Excluir categoria que tem produtos. | Exclusão bloqueada com mensagem explicativa. |
| CT13 | RN07 | Excluir produto que tem movimentações. | Exclusão bloqueada. |
| CT14 | RF08 | Filtrar histórico por "Somente saídas". | Só aparecem saídas. |
| CT15 | RNF03 | Abrir o sistema no celular. | Menu ☰ funciona e as tabelas ficam legíveis. |

## 3. Problemas encontrados nos testes internos

| # | Problema | Como foi encontrado | Correção |
|---|---|---|---|
| 1 | A busca por "agua" não encontrava "Água Mineral". | Teste manual no navegador. | Criado o campo `texto_busca`, com código e nome sem acentos e em minúsculas, atualizado automaticamente. Foram adicionados 2 testes automatizados para evitar regressão. |
| 2 | No formulário de movimentação, a checagem de "saída maior que o estoque" no navegador era apagada no momento do envio. | Revisão de código. | A validação extra passou a ser registrada como validador do campo e é reaplicada no envio. |

Os problemas encontrados pelos colegas estão no **Laudo de Qualidade**.
