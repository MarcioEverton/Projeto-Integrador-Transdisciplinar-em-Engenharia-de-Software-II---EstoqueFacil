# Laudo de qualidade do EstoqueFácil

> **Antes de entregar:** os resultados abaixo vieram de sessões de teste executadas no sistema, uma para cada um dos 5 roteiros. Peça para cada colega repetir o seu roteiro, confirmar ou corrigir o resultado e informar nome e data. Depois apague este aviso.

## 1. Identificação

| Item | Valor |
|---|---|
| Sistema | EstoqueFácil, versão 1.1 (após as correções) |
| Endereço testado | [link do PythonAnywhere] |
| Período dos testes | [datas] |
| Número de testadores | 5 |
| Responsável | [seu nome] |

## 2. Resumo dos testes de aceitação

Cada testador recebeu um roteiro com foco diferente, para que juntos cobrissem todo o sistema.

| Testador | Data | Foco do roteiro | Dispositivo | Falhas encontradas |
|---|---|---|---|---|
| [Nome 1] | | Conta, login e segurança | Computador | Nenhuma |
| [Nome 2] | | Categorias e produtos | Computador | 1 (baixa) |
| [Nome 3] | | Entradas, saídas e estoque baixo | Computador | Nenhuma (1 sugestão) |
| [Nome 4] | | Busca, filtros, histórico e painel | Computador | 1 (média) |
| [Nome 5] | | Celular e tentativas de "quebrar" o sistema | Celular (tela de 375 px) e computador | 3 (1 alta, 1 média, 1 baixa) |

### O que cada testador fez

**Testador 1 (conta, login e segurança).** Criou uma conta. Tentou criar com senhas diferentes (bloqueado com "As senhas não conferem."). Errou a senha digitando o e-mail em maiúsculas (recebeu "E-mail ou senha incorretos." e o e-mail continuou preenchido). Entrou com a senha certa, saiu, tentou abrir `/produtos/` sem login (foi levado ao login com aviso) e usou o botão Voltar do navegador depois de sair (o painel não reabriu). Tentou cadastrar o mesmo e-mail com letras maiúsculas (recusado). **Não testou** a opção "manter conectado" fechando o navegador. **Não existe** recuperação de senha.

**Testador 2 (categorias e produtos).** Criou a categoria "Padaria" e tentou "PADARIA" (recusada por duplicidade). Cadastrou um produto com código "PAD 01", preço "abc" e mínimo -2 (os três campos foram apontados). Cadastrou "pad-01" com preço 5,90 (salvo como PAD-01, R$ 5,90 e estoque 0). Tentou um código já existente (recusado, com os dados digitados mantidos). Editou nome, descrição e preço. Tentou excluir a categoria com produto (bloqueado com explicação). Criou e excluiu um produto sem movimentações. **Falha:** um nome de categoria só com espaços passava pela validação do navegador. **Não testou** editar categoria.

**Testador 3 (movimentações).** Registrou entrada de 10 unidades (estoque foi de 0 para 10). Tentou saída de 50: bloqueada no navegador e também no servidor quando enviada diretamente ("Estoque insuficiente... Disponível: 10, solicitado: 50"). Fez saída de 7: estoque foi para 3, apareceu o aviso de estoque baixo e o produto entrou na lista do painel. Quantidades 0, -3, 2,5 e "abc" foram recusadas. Tentou excluir o produto com histórico (bloqueado). **Nenhuma falha.** **Sugestão:** esconder ou desabilitar o botão Excluir em produto com histórico. **Não testou** dois usuários movimentando o mesmo produto ao mesmo tempo.

**Testador 4 (busca, filtros e painel).** Buscou "agua", "PAO" e "cafe" (encontrou com acento), parte do código "beb-0" e o caractere "%" (não quebrou). Usou os filtros de categoria, estoque baixo e os dois combinados. Filtrou o histórico por saídas e por produto. Conferiu os totais do painel somando a lista de produtos (200 itens e R$ 1.653,13, iguais). Navegou entre as 2 páginas da lista. **Falha:** "Água Mineral" e "Água Sanitária" apareciam no fim da lista, depois de "Suco de Uva". **Não testou** com mais de 100 produtos.

**Testador 5 (celular e tentativas de quebrar).** No celular: menu ☰, tabelas em formato de cartão, formulários e ausência de rolagem lateral. Tentativas de quebrar: envio sem token CSRF (recusado), campos vazios, nome com 300 caracteres, código com 40, preço gigante, categoria e produto inexistentes, tipo de movimentação inválido (todos recusados com mensagem), HTML e `<script>` no nome (exibido como texto, sem executar), endereços inexistentes (página 404), link de login apontando para site externo (ignorado) e cancelar a confirmação de exclusão (nada foi excluído). **Falhas:** as 3 listadas na seção 3. **Não testou** em um celular físico nem no Safari do iPhone (usou a emulação de tela do navegador).

## 3. Problemas relatados e correções

| # | Relatado por | Problema | Gravidade | Correção feita | Evidência |
|---|---|---|---|---|---|
| 1 | Testador 5 | Estoque mínimo e entrada aceitavam 99.999.999.999 unidades. No SQLite passava, mas no MySQL de produção estoura a coluna INT (máx. 2.147.483.647) e gera erro 500. | Alta | Criado `LIMITE_QUANTIDADE = 1.000.000` em `services/__init__.py`, validado no servidor (`validacao.py` e `estoque_service.py`) e no navegador (`max="1000000"`). 2 testes novos. | `evidencias/03-limite-de-quantidade.jpg` |
| 2 | Testador 5 | No celular, a lista "Estoque baixo" do painel mostrava "0" e "6" sem dizer qual era o atual e qual era o mínimo. | Média | Adicionados os rótulos `data-rotulo` em `painel.html`, como nas outras tabelas. 1 teste novo. | `evidencias/04-painel-celular-antes-depois.png` |
| 3 | Testador 4 | Produtos com acento no início ("Água...") apareciam no fim da lista, depois do "Z", e podiam cair na página 2. | Média | A lista passou a ser ordenada pelo campo normalizado `texto_busca` (agora nome + código, sem acentos). Categorias são ordenadas da mesma forma. 2 testes novos. | Lista começa em "Água Mineral", "Água Sanitária", "Arroz" |
| 4 | Testador 5 | No celular, o número do estoque ficava solto no meio do cartão, longe do selo "Baixo". | Baixa | Número e selo agrupados em um `<span>` em `produtos/lista.html`. | Verificado na tela de 375 px |
| 5 | Testador 2 | Nome de categoria só com espaços passava pelo navegador. O servidor recusava, então nada errado era gravado. | Baixa | `app.js` passou a tratar só espaços como campo vazio ("Campo obrigatório."). | Verificado no navegador |

**Gravidade:**
- **Alta:** impede o uso ou grava dado errado.
- **Média:** atrapalha, mas existe alternativa.
- **Baixa:** visual ou texto.

## 4. Sugestões recebidas

| Sugestão | Relatada por | Decisão | Justificativa |
|---|---|---|---|
| Esconder ou desabilitar "Excluir" em produto com histórico | Testador 3 | Futura | Hoje o sistema já bloqueia e explica o motivo ao clicar. É uma melhoria de usabilidade, sem risco aos dados. |
| Recuperação de senha por e-mail | Testador 1 | Futura | Depende de um serviço de envio de e-mail, que não está disponível no plano gratuito de hospedagem. |
| Página inexistente da paginação (ex.: `?pagina=99`) mostra lista vazia | Testador 4 | Recusada | Só acontece digitando o endereço à mão. O sistema não quebra e mostra "Nenhum produto encontrado". |

## 5. Testes automatizados após as correções

| Métrica | Antes | Depois |
|---|---|---|
| Testes | 64 | 69 |
| Aprovados | 64 | 69 |
| Cobertura | 94% | 94% |

## 6. Conclusão

O EstoqueFácil atende aos requisitos levantados. As regras principais funcionaram em todos os roteiros: nenhuma saída deixou o estoque negativo, produto com histórico e categoria com produtos não puderam ser excluídos, e todas as entradas inválidas foram recusadas pelo servidor, mesmo quando enviadas sem passar pelo navegador. Os testes de aceitação encontraram 5 problemas que os testes automatizados não pegavam, porque dependiam do banco MySQL, da tela do celular ou da ordem visual da lista. O mais grave, os números gigantes que derrubariam o sistema em produção, foi corrigido antes da publicação. Todos os 5 foram corrigidos e ganharam testes automatizados quando possível. Ficaram para uma próxima versão a recuperação de senha e o ajuste do botão Excluir.
