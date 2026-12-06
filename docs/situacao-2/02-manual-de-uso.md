# Manual de uso do EstoqueFácil

## 1. Acesso

1. Abra o endereço do sistema no navegador do computador ou do celular.
2. Se ainda não tiver conta, clique em **Cadastre-se**. Informe nome, e-mail e uma senha com pelo menos 6 caracteres.
3. Entre com seu e-mail e senha. Marque **Manter conectado** se o computador for só seu.

> Para testar sem criar conta, use o usuário de demonstração: **demo@estoquefacil.com**, senha **demo123**.

## 2. Painel

É a primeira tela após o login. Ela mostra:
- Quantos produtos e categorias existem, quantas unidades há em estoque e quanto elas valem em reais.
- A lista **Estoque baixo**, com os produtos que chegaram ao estoque mínimo. O botão **Repor** abre uma entrada já preenchida.
- As 5 últimas movimentações.

## 3. Categorias

1. No menu, clique em **Categorias** e depois em **+ Nova categoria**.
2. Informe o nome, como "Bebidas", e uma descrição opcional. Clique em **Salvar**.
3. Para alterar, use **Editar**. Para remover, use **Excluir**. Uma categoria só pode ser excluída se não tiver produtos.

## 4. Produtos

1. No menu, clique em **Produtos** e depois em **+ Novo produto**.
2. Preencha:
   - **Código:** identificador único sem espaços, como `BEB-001`.
   - **Categoria**, **Nome** e **Descrição**, que é opcional.
   - **Preço:** aceita vírgula, como `12,50`.
   - **Estoque mínimo:** quando o estoque chegar a esse número, o sistema avisa.
3. Clique em **Salvar**. O produto começa com estoque **zero**.
4. Para adicionar unidades, registre uma **Entrada**. Veja a seção 5.

**Buscar:** digite parte do nome ou do código. Acentos e maiúsculas não importam. Filtre por categoria ou marque **Só estoque baixo**.

**Detalhe:** clique no nome do produto para ver seus dados e todo o histórico de entradas e saídas.

## 5. Entradas e saídas

1. Clique em **+ Entrada** ou **− Saída** no painel ou no detalhe do produto. Também pode usar **Movimentações** e depois **+ Nova movimentação**.
2. Escolha o tipo:
   - **Entrada:** compra de mercadoria ou devolução de cliente.
   - **Saída:** venda, perda ou consumo.
3. Escolha o produto. O sistema mostra o estoque atual.
4. Informe a quantidade e, se quiser, uma observação, como "NF 1234" ou "venda balcão".
5. Clique em **Registrar**.

O sistema **não permite** saída maior que o estoque disponível. Se o produto ficar com estoque baixo, aparece um aviso amarelo.

## 6. Histórico

Em **Movimentações** aparecem todas as entradas e saídas, da mais recente para a mais antiga. Filtre por produto ou por tipo. Cada linha mostra quem fez a operação e quando.

## 7. Sair

Clique em **Sair**, no canto superior direito. No celular, ele fica no menu ☰.

## Perguntas frequentes

**Por que não consigo editar a quantidade do produto?**
Para manter o histórico confiável, a quantidade só muda por entradas e saídas. Se a contagem física estiver diferente, registre uma entrada ou saída de ajuste com a observação "Ajuste de inventário".

**Por que não consigo excluir um produto?**
Produtos que já tiveram movimentações não podem ser excluídos, para não apagar o histórico.
