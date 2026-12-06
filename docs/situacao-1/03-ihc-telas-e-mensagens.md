# Situação 1 · IHC: telas, navegação e mensagens

## Princípios de design adotados

- **Consistência.** Todas as páginas usam o mesmo menu, as mesmas cores e os mesmos botões. O botão verde é sempre a ação principal, o cinza a secundária e o vermelho a exclusão.
- **Prevenção de erros.** A quantidade em estoque não é editável. Saídas maiores que o estoque são bloqueadas ainda no navegador. Toda exclusão pede confirmação.
- **Visibilidade do estado do sistema.** Após cada ação aparece uma mensagem colorida: verde para sucesso, vermelha para erro, amarela para aviso e azul para informação.
- **Reconhecimento em vez de memorização.** O formulário de movimentação mostra o estoque atual de cada produto e calcula o saldo após a operação.
- **Responsividade.** Em telas pequenas o menu vira um botão ☰ e as tabelas viram cartões empilhados.

## Mapa de navegação

```mermaid
flowchart TD
    L[Login] <--> CA[Criar conta]
    L --> P[Painel]
    P --> PR[Produtos: lista]
    P --> CT[Categorias: lista]
    P --> MV[Movimentações: histórico]
    P --> NM[Nova movimentação]
    PR --> PN[Novo produto]
    PR --> PD[Detalhe do produto]
    PD --> PE[Editar produto]
    PD --> NM
    CT --> CN[Nova categoria]
    CT --> CE[Editar categoria]
    CT --> PR
    MV --> NM
    MV --> PD
```

## Telas

| Tela | Endereço | Conteúdo principal |
|---|---|---|
| Login | `/login` | E-mail, senha, "Manter conectado" e link para criar conta. |
| Criar conta | `/cadastro` | Nome, e-mail, senha e confirmação. |
| Painel | `/` | Indicadores, tabela de estoque baixo com botão "Repor" e as cinco últimas movimentações. |
| Produtos | `/produtos/` | Busca, filtros, tabela paginada com selos "Baixo" e "Zerado". |
| Novo / editar produto | `/produtos/novo`, `/produtos/<id>/editar` | Código, categoria, nome, descrição, preço e estoque mínimo. |
| Detalhe do produto | `/produtos/<id>` | Indicadores do produto, dados cadastrais e histórico de movimentações. |
| Categorias | `/categorias/` | Tabela com nome, descrição e quantidade de produtos. |
| Nova / editar categoria | `/categorias/nova`, `/categorias/<id>/editar` | Nome e descrição. |
| Movimentações | `/movimentacoes/` | Histórico paginado com filtros por produto e tipo. |
| Nova movimentação | `/movimentacoes/nova` | Tipo, produto com estoque atual, quantidade e observação. |
| Página de erro | qualquer | Código do erro, título, explicação e botão "Voltar ao início". |

> **Protótipo:** o protótipo funcional é o próprio sistema publicado. As capturas de tela estão abaixo e na pasta `docs/telas/`.

| Login | Painel |
|---|---|
| ![Login](../telas/00-login.jpg) | ![Painel](../telas/01-painel.jpg) |
| **Produtos** | **Detalhe do produto** |
| ![Produtos](../telas/02-produtos.jpg) | ![Detalhe](../telas/03-detalhe-produto.jpg) |
| **Saída bloqueada (prevenção de erro)** | **Histórico de movimentações** |
| ![Saída bloqueada](../telas/04-saida-bloqueada.jpg) | ![Histórico](../telas/05-historico.jpg) |

## Mensagens do sistema

### Mensagens de erro

| Situação | Mensagem exibida |
|---|---|
| Login inválido | E-mail ou senha incorretos. |
| Acesso sem login | Faça login para acessar esta página. |
| E-mail já cadastrado | Já existe uma conta com este e-mail. |
| Senha curta | A senha deve ter pelo menos 6 caracteres. |
| Senhas diferentes | A confirmação de senha não confere. |
| Categoria sem nome | Informe o nome da categoria. |
| Categoria duplicada | Já existe uma categoria com este nome. |
| Excluir categoria com produtos | Não é possível excluir a categoria "X" porque ela possui N produto(s). Mova ou exclua os produtos primeiro. |
| Código de produto duplicado | Já existe um produto com este código. |
| Código com espaço | O código deve ter até 30 caracteres, sem espaços (letras, números, - _ .). |
| Preço inválido | Preço inválido. Use o formato 12,50. |
| Preço negativo | O preço não pode ser negativo. |
| Categoria não escolhida | Selecione uma categoria válida. |
| Quantidade inválida | A quantidade deve ser um número inteiro. / A quantidade deve ser maior que zero. |
| Saída maior que o estoque | Estoque insuficiente para "X". Disponível: N, solicitado: M. |
| Excluir produto com histórico | Não é possível excluir "X" porque ele possui movimentações registradas. O histórico precisa ser preservado. |
| Página inexistente (404) | O endereço acessado não existe ou o registro foi removido. |
| Erro interno (500) | Ocorreu um erro inesperado. Tente novamente em instantes. |
| Formulário expirado (400) | Token de segurança inválido. Recarregue a página e tente novamente. |

### Mensagens de sucesso e aviso

| Situação | Mensagem |
|---|---|
| Login | Bem-vindo(a), Nome! |
| Conta criada | Conta criada com sucesso. Faça login para continuar. |
| Produto criado | Produto "X" cadastrado. Registre uma entrada para adicionar estoque. |
| Movimentação | Entrada/Saída de N unidade(s) de "X" registrada. Estoque atual: M. |
| Estoque baixo após saída | Atenção: "X" está com estoque baixo. |
| Sem categorias ao criar produto | Cadastre pelo menos uma categoria antes de cadastrar produtos. |
