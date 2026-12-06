"""Testes de integração: requisições HTTP passando por controller, service, model e banco."""
from app import create_app
from app.extensions import db
from app.models import Categoria, Movimentacao, Produto, Usuario


def texto(resposta):
    return resposta.get_data(as_text=True)


# ---------- Autenticação ----------

def test_rota_protegida_redireciona_para_login(cliente):
    resposta = cliente.get("/produtos/")
    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]


def test_cadastro_e_login(cliente):
    resposta = cliente.post("/cadastro", data={"nome": "João Silva", "email": "JOAO@x.com",
                                               "senha": "abc123", "confirmacao": "abc123"})
    assert resposta.status_code == 302
    assert db.session.execute(db.select(Usuario).filter_by(email="joao@x.com")).scalar()

    resposta = cliente.post("/login", data={"email": "joao@x.com", "senha": "abc123"}, follow_redirects=True)
    assert "Bem-vindo(a), João Silva!" in texto(resposta)


def test_login_com_senha_errada(cliente, usuario):
    resposta = cliente.post("/login", data={"email": "maria@teste.com", "senha": "errada"})
    assert resposta.status_code == 401
    assert "E-mail ou senha incorretos." in texto(resposta)


def test_cadastro_com_erros_mostra_mensagens(cliente):
    resposta = cliente.post("/cadastro", data={"nome": "", "email": "x", "senha": "1", "confirmacao": "2"})
    assert resposta.status_code == 400
    assert "Informe um e-mail válido." in texto(resposta)


def test_login_nao_redireciona_para_site_externo(cliente, usuario):
    resposta = cliente.post("/login?next=https://site-malicioso.com",
                            data={"email": "maria@teste.com", "senha": "senha123"})
    assert resposta.headers["Location"] == "/"


def test_logout(cliente_logado):
    resposta = cliente_logado.post("/logout", follow_redirects=True)
    assert "Você saiu do sistema." in texto(resposta)
    assert cliente_logado.get("/").status_code == 302


# ---------- Painel ----------

def test_painel_exibe_indicadores(cliente_logado, produto):
    resposta = cliente_logado.get("/")
    assert resposta.status_code == 200
    assert "Valor em estoque" in texto(resposta)
    assert "R$ 99,90" in texto(resposta)


def test_painel_estoque_baixo_tem_rotulos_no_celular(cliente_logado, produto, usuario):
    # Encontrado no teste do colega 5: no celular, "Atual" e "Mínimo" apareciam sem rótulo.
    cliente_logado.post("/movimentacoes/nova", data={"tipo": "SAIDA", "produto_id": str(produto.id),
                                                     "quantidade": "8"})
    pagina = texto(cliente_logado.get("/"))
    assert 'data-rotulo="Atual"' in pagina and 'data-rotulo="Mínimo"' in pagina


# ---------- Categorias ----------

def test_crud_de_categoria(cliente_logado):
    cliente_logado.post("/categorias/nova", data={"nome": "Limpeza", "descricao": "Produtos"})
    categoria = db.session.execute(db.select(Categoria).filter_by(nome="Limpeza")).scalar()
    assert categoria is not None

    cliente_logado.post(f"/categorias/{categoria.id}/editar", data={"nome": "Limpeza Pesada"})
    assert db.session.get(Categoria, categoria.id).nome == "Limpeza Pesada"

    resposta = cliente_logado.post(f"/categorias/{categoria.id}/excluir", follow_redirects=True)
    assert "Categoria excluída." in texto(resposta)
    assert db.session.get(Categoria, categoria.id) is None


def test_categoria_sem_nome_retorna_erro(cliente_logado):
    resposta = cliente_logado.post("/categorias/nova", data={"nome": ""})
    assert resposta.status_code == 400
    assert "Informe o nome da categoria." in texto(resposta)


def test_excluir_categoria_com_produtos_mostra_erro(cliente_logado, produto, categoria):
    resposta = cliente_logado.post(f"/categorias/{categoria.id}/excluir", follow_redirects=True)
    assert "Não é possível excluir a categoria" in texto(resposta)


# ---------- Produtos ----------

def test_novo_produto_sem_categorias_redireciona(cliente_logado):
    resposta = cliente_logado.get("/produtos/novo")
    assert resposta.status_code == 302
    assert "/categorias/nova" in resposta.headers["Location"]


def test_cadastrar_produto(cliente_logado, categoria):
    resposta = cliente_logado.post("/produtos/novo", data={
        "codigo": "BEB-100", "nome": "Chá Gelado", "preco": "4,75",
        "estoque_minimo": "3", "categoria_id": str(categoria.id)}, follow_redirects=True)
    assert "Chá Gelado" in texto(resposta)
    produto = db.session.execute(db.select(Produto).filter_by(codigo="BEB-100")).scalar()
    assert produto.quantidade == 0
    assert str(produto.preco) == "4.75"


def test_cadastrar_produto_invalido_mantem_dados_digitados(cliente_logado, categoria):
    resposta = cliente_logado.post("/produtos/novo", data={
        "codigo": "X-1", "nome": "Nome Mantido", "preco": "abc", "categoria_id": str(categoria.id)})
    assert resposta.status_code == 400
    assert "Nome Mantido" in texto(resposta)
    assert "Preço inválido" in texto(resposta)


def test_editar_produto(cliente_logado, produto, categoria):
    cliente_logado.post(f"/produtos/{produto.id}/editar", data={
        "codigo": "BEB-001", "nome": "Refrigerante 2 Litros", "preco": "10,50",
        "estoque_minimo": "4", "categoria_id": str(categoria.id)})
    atualizado = db.session.get(Produto, produto.id)
    assert atualizado.nome == "Refrigerante 2 Litros"
    assert atualizado.quantidade == 10  # editar não altera a quantidade


def test_busca_de_produtos(cliente_logado, produto):
    assert "Refrigerante 2L" in texto(cliente_logado.get("/produtos/?busca=refri"))
    assert "Refrigerante 2L" in texto(cliente_logado.get("/produtos/?busca=beb-001"))
    assert "Nenhum produto encontrado" in texto(cliente_logado.get("/produtos/?busca=inexistente"))


def test_busca_ignora_acentos_e_maiusculas(cliente_logado, categoria):
    cliente_logado.post("/produtos/novo", data={"codigo": "LIM-009", "nome": "Água Sanitária",
                                                "preco": "4,00", "categoria_id": str(categoria.id)})
    assert "Água Sanitária" in texto(cliente_logado.get("/produtos/?busca=agua sanit"))
    assert "Água Sanitária" in texto(cliente_logado.get("/produtos/?busca=ÁGUA"))


def test_busca_atualiza_quando_nome_muda(cliente_logado, produto, categoria):
    cliente_logado.post(f"/produtos/{produto.id}/editar", data={
        "codigo": "BEB-001", "nome": "Guaraná 2L", "preco": "9,99", "categoria_id": str(categoria.id)})
    assert "Guaraná 2L" in texto(cliente_logado.get("/produtos/?busca=guarana"))


def test_lista_de_produtos_em_ordem_alfabetica_ignorando_acentos(cliente_logado, categoria):
    for codigo, nome in [("Z-1", "Suco de Uva"), ("Z-2", "Água Mineral"), ("Z-3", "Arroz")]:
        cliente_logado.post("/produtos/novo", data={"codigo": codigo, "nome": nome, "preco": "1,00",
                                                    "categoria_id": str(categoria.id)})
    cliente_logado.get("/produtos/")  # consome as mensagens de "cadastrado"
    pagina = texto(cliente_logado.get("/produtos/"))
    assert pagina.index("Água Mineral") < pagina.index("Arroz") < pagina.index("Suco de Uva")


def test_lista_de_categorias_em_ordem_alfabetica_ignorando_acentos(cliente_logado):
    for nome in ["Utilidades", "Áudio", "Bebidas"]:
        cliente_logado.post("/categorias/nova", data={"nome": nome})
    cliente_logado.get("/categorias/")  # consome as mensagens de "criada"
    pagina = texto(cliente_logado.get("/categorias/"))
    assert pagina.index("Áudio") < pagina.index("Bebidas") < pagina.index("Utilidades")


def test_filtro_estoque_baixo(cliente_logado, produto):
    assert "Nenhum produto encontrado" in texto(cliente_logado.get("/produtos/?estoque_baixo=1"))


def test_produto_inexistente_retorna_404(cliente_logado):
    resposta = cliente_logado.get("/produtos/9999")
    assert resposta.status_code == 404
    assert "Página não encontrada" in texto(resposta)


# ---------- Movimentações ----------

def test_registrar_saida_pela_tela(cliente_logado, produto):
    resposta = cliente_logado.post("/movimentacoes/nova", data={
        "produto_id": str(produto.id), "tipo": "SAIDA", "quantidade": "8", "observacao": "Venda"},
        follow_redirects=True)
    assert "Estoque atual: 2." in texto(resposta)
    assert "está com estoque baixo" in texto(resposta)
    assert db.session.get(Produto, produto.id).quantidade == 2


def test_saida_maior_que_estoque_pela_tela(cliente_logado, produto):
    resposta = cliente_logado.post("/movimentacoes/nova", data={
        "produto_id": str(produto.id), "tipo": "SAIDA", "quantidade": "50"})
    assert resposta.status_code == 400
    assert "Estoque insuficiente" in texto(resposta)
    assert db.session.scalar(db.select(db.func.count(Movimentacao.id))) == 0


def test_historico_filtra_por_tipo(cliente_logado, produto):
    cliente_logado.post("/movimentacoes/nova", data={"produto_id": str(produto.id), "tipo": "ENTRADA",
                                                     "quantidade": "1", "observacao": "obs-entrada"})
    cliente_logado.post("/movimentacoes/nova", data={"produto_id": str(produto.id), "tipo": "SAIDA",
                                                     "quantidade": "1", "observacao": "obs-saida"})
    pagina = texto(cliente_logado.get("/movimentacoes/?tipo=SAIDA"))
    assert "obs-saida" in pagina
    assert "obs-entrada" not in pagina


# ---------- Segurança ----------

def test_post_sem_token_csrf_e_rejeitado():
    app = create_app("teste")
    app.config["CSRF_ENABLED"] = True
    with app.app_context():
        resposta = app.test_client().post("/login", data={"email": "a@a.com", "senha": "x"})
        assert resposta.status_code == 400
        assert "Token de segurança inválido" in resposta.get_data(as_text=True)
        db.drop_all()
        db.engine.dispose()


# ---------- Todas as telas abrem sem erro ----------

def test_todas_as_telas_abrem_com_dados_de_demonstracao(cliente):
    from app.seed import USUARIO_DEMO, popular_banco
    popular_banco()
    popular_banco()  # rodar duas vezes não pode duplicar dados
    assert db.session.scalar(db.select(db.func.count(Produto.id))) == 10

    cliente.post("/login", data={"email": USUARIO_DEMO["email"], "senha": USUARIO_DEMO["senha"]})
    produto = db.session.execute(db.select(Produto).filter_by(codigo="MER-002")).scalar()
    categoria = produto.categoria
    paginas = [
        "/", "/categorias/", "/categorias/nova", f"/categorias/{categoria.id}/editar",
        "/produtos/", "/produtos/?pagina=2", "/produtos/novo", f"/produtos/{produto.id}",
        f"/produtos/{produto.id}/editar", "/movimentacoes/", "/movimentacoes/?pagina=2",
        f"/movimentacoes/nova?produto_id={produto.id}&tipo=SAIDA",
    ]
    for url in paginas:
        resposta = cliente.get(url)
        assert resposta.status_code == 200, url


def test_excluir_produto_pela_tela(cliente_logado, produto):
    resposta = cliente_logado.post(f"/produtos/{produto.id}/excluir", follow_redirects=True)
    assert "Produto excluído." in texto(resposta)


def test_excluir_produto_com_historico_pela_tela(cliente_logado, produto):
    cliente_logado.post("/movimentacoes/nova", data={"produto_id": str(produto.id), "tipo": "ENTRADA",
                                                     "quantidade": "1"})
    resposta = cliente_logado.post(f"/produtos/{produto.id}/excluir", follow_redirects=True)
    assert "O histórico precisa ser preservado." in texto(resposta)
    assert db.session.get(Produto, produto.id) is not None
