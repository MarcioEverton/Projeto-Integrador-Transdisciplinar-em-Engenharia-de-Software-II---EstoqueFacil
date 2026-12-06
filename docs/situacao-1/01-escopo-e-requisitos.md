# Situação 1 · Escopo e requisitos

## Problema

Pequenos comércios, como mercadinhos, lojas de bairro e farmácias pequenas, costumam controlar o estoque em cadernos ou planilhas. Isso causa três problemas recorrentes:

1. **Ruptura de estoque.** O produto acaba e ninguém percebe a tempo de comprar.
2. **Falta de histórico.** Não se sabe quem retirou mercadoria, quando, nem por quê.
3. **Erros de contagem.** Saídas registradas a mais deixam o estoque "negativo" na planilha.

## Solução proposta

O **EstoqueFácil** é um sistema web, acessível pelo computador ou pelo celular, que registra produtos, categorias e cada entrada ou saída de mercadoria. O sistema calcula o estoque automaticamente, impede saídas maiores que o disponível e avisa quando um produto chega ao estoque mínimo.

## Público-alvo e atores

| Ator | Descrição |
|---|---|
| Visitante | Pessoa ainda não autenticada. Pode criar conta e fazer login. |
| Usuário (operador) | Funcionário ou dono do comércio. Usa todas as funções do sistema. |

## Escopo

**Dentro do escopo:**
- Cadastro de usuários e autenticação.
- Cadastro de categorias e produtos.
- Registro de entradas e saídas de estoque.
- Histórico de movimentações com filtros.
- Painel com indicadores e alerta de estoque baixo.

**Fora do escopo, para versões futuras:**
- Emissão de nota fiscal e integração com caixa ou PDV.
- Controle por lote e validade.
- Perfis de permissão diferentes, como administrador e operador.
- Relatórios em PDF ou Excel.

## Requisitos funcionais

| ID | Requisito | Prioridade |
|---|---|---|
| RF01 | O sistema deve permitir que um visitante crie uma conta com nome, e-mail e senha. | Alta |
| RF02 | O sistema deve autenticar o usuário por e-mail e senha e permitir sair do sistema. | Alta |
| RF03 | O sistema deve permitir cadastrar, listar, editar e excluir categorias. | Alta |
| RF04 | O sistema deve permitir cadastrar, listar, editar, detalhar e excluir produtos. | Alta |
| RF05 | O sistema deve permitir buscar produtos por nome ou código, ignorando acentos e maiúsculas, e filtrar por categoria e por estoque baixo. | Média |
| RF06 | O sistema deve registrar entradas e saídas de estoque, informando produto, quantidade e observação. | Alta |
| RF07 | O sistema deve atualizar a quantidade do produto automaticamente a cada movimentação. | Alta |
| RF08 | O sistema deve exibir o histórico de movimentações, com filtro por produto e por tipo. | Média |
| RF09 | O sistema deve exibir um painel com total de produtos, categorias, itens, valor em estoque, produtos com estoque baixo e últimas movimentações. | Média |

## Regras de negócio

| ID | Regra |
|---|---|
| RN01 | Uma saída não pode ser maior que a quantidade disponível. O estoque nunca fica negativo. |
| RN02 | A quantidade de uma movimentação deve ser um número inteiro maior que zero. |
| RN03 | A quantidade do produto só muda por meio de movimentações. Ela não pode ser editada diretamente. |
| RN04 | Um produto está com estoque baixo quando a quantidade atual é menor ou igual ao estoque mínimo. |
| RN05 | O código do produto e o nome da categoria são únicos. O e-mail do usuário também é único. |
| RN06 | Uma categoria com produtos vinculados não pode ser excluída. |
| RN07 | Um produto com movimentações registradas não pode ser excluído, para preservar o histórico. |
| RN08 | Toda movimentação registra o usuário responsável e a data e hora. |

## Requisitos não funcionais

| ID | Requisito |
|---|---|
| RNF01 | Segurança: senhas armazenadas apenas como hash (scrypt). Todas as páginas internas exigem login. Formulários protegidos contra CSRF. |
| RNF02 | Usabilidade: interface em português, mensagens de erro claras e validação no navegador antes do envio. |
| RNF03 | Responsividade: a interface deve funcionar em telas de celular a partir de 360 px de largura. |
| RNF04 | Manutenibilidade: código organizado no padrão MVC, com testes automatizados cobrindo pelo menos 80% do código. |
| RNF05 | Portabilidade: o banco de dados é acessado via ORM, o SQLAlchemy. Ele funciona com SQLite no desenvolvimento e MySQL em produção. |
| RNF06 | Desempenho: listagens paginadas com 10 registros por página. |

## Melhorias em relação ao planejamento inicial (KaiZen)

Durante a revisão do projeto foram feitos estes ajustes:

- A quantidade em estoque deixou de ser um campo editável no cadastro do produto. Agora ela só muda por movimentações, conforme a RN03. Isso garante que o histórico sempre explique o saldo.
- Foi incluída a regra que impede excluir produtos com histórico, a RN07.
- A busca passou a ignorar acentos. Assim, "agua" encontra "Água Mineral". O problema foi encontrado durante os testes internos.
- Foi incluído o alerta de estoque baixo logo após registrar uma saída.
