-- =====================================================================
-- EstoqueFácil: projeto físico do banco de dados
-- SGBD: MySQL 8 (InnoDB, utf8mb4)
-- Gerado a partir dos modelos SQLAlchemy em app/models e revisado à mão.
-- A aplicação também cria estas tabelas sozinha (db.create_all()) na
-- primeira execução; este script serve como documentação e para criação manual.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS estoque_facil
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE estoque_facil;

-- ---------------------------------------------------------------------
-- Usuários que acessam o sistema
-- ---------------------------------------------------------------------
CREATE TABLE usuarios (
    id          INT          NOT NULL AUTO_INCREMENT,
    nome        VARCHAR(100) NOT NULL,
    email       VARCHAR(120) NOT NULL,
    senha_hash  VARCHAR(255) NOT NULL COMMENT 'Hash scrypt gerado pelo Werkzeug; a senha nunca é gravada em texto puro',
    criado_em   DATETIME     NOT NULL COMMENT 'UTC',
    CONSTRAINT pk_usuarios PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE UNIQUE INDEX ix_usuarios_email ON usuarios (email);

-- ---------------------------------------------------------------------
-- Categorias de produtos
-- ---------------------------------------------------------------------
CREATE TABLE categorias (
    id         INT          NOT NULL AUTO_INCREMENT,
    nome       VARCHAR(60)  NOT NULL,
    descricao  VARCHAR(255) NULL,
    CONSTRAINT pk_categorias PRIMARY KEY (id),
    CONSTRAINT uq_categorias_nome UNIQUE (nome)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Produtos controlados no estoque
-- ---------------------------------------------------------------------
CREATE TABLE produtos (
    id              INT            NOT NULL AUTO_INCREMENT,
    codigo          VARCHAR(30)    NOT NULL COMMENT 'Código interno/SKU, gravado em maiúsculas',
    nome            VARCHAR(120)   NOT NULL,
    descricao       TEXT           NULL,
    preco           DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    quantidade      INT            NOT NULL DEFAULT 0 COMMENT 'Só é alterada por movimentações',
    estoque_minimo  INT            NOT NULL DEFAULT 0,
    categoria_id    INT            NOT NULL,
    texto_busca     VARCHAR(160)   NOT NULL DEFAULT '' COMMENT 'Nome + código sem acentos, para busca e ordem alfabética',
    criado_em       DATETIME       NOT NULL COMMENT 'UTC',
    atualizado_em   DATETIME       NOT NULL COMMENT 'UTC',
    CONSTRAINT pk_produtos PRIMARY KEY (id),
    CONSTRAINT fk_produtos_categoria FOREIGN KEY (categoria_id) REFERENCES categorias (id),
    CONSTRAINT ck_produto_quantidade CHECK (quantidade >= 0),
    CONSTRAINT ck_produto_preco CHECK (preco >= 0),
    CONSTRAINT ck_produto_estoque_minimo CHECK (estoque_minimo >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE UNIQUE INDEX ix_produtos_codigo ON produtos (codigo);
CREATE INDEX ix_produtos_texto_busca ON produtos (texto_busca);

-- ---------------------------------------------------------------------
-- Movimentações de estoque (entradas e saídas)
-- ---------------------------------------------------------------------
CREATE TABLE movimentacoes (
    id          INT          NOT NULL AUTO_INCREMENT,
    tipo        VARCHAR(7)   NOT NULL COMMENT 'ENTRADA ou SAIDA',
    quantidade  INT          NOT NULL,
    observacao  VARCHAR(255) NULL,
    data_hora   DATETIME     NOT NULL COMMENT 'UTC',
    produto_id  INT          NOT NULL,
    usuario_id  INT          NOT NULL,
    CONSTRAINT pk_movimentacoes PRIMARY KEY (id),
    CONSTRAINT fk_movimentacoes_produto FOREIGN KEY (produto_id) REFERENCES produtos (id),
    CONSTRAINT fk_movimentacoes_usuario FOREIGN KEY (usuario_id) REFERENCES usuarios (id),
    CONSTRAINT ck_movimentacao_quantidade CHECK (quantidade > 0),
    CONSTRAINT ck_movimentacao_tipo CHECK (tipo IN ('ENTRADA', 'SAIDA'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE INDEX ix_movimentacoes_data_hora ON movimentacoes (data_hora);

-- ---------------------------------------------------------------------
-- Consultas úteis
-- ---------------------------------------------------------------------
-- Produtos com estoque baixo:
--   SELECT codigo, nome, quantidade, estoque_minimo FROM produtos
--   WHERE quantidade <= estoque_minimo ORDER BY quantidade;
--
-- Valor total em estoque:
--   SELECT SUM(preco * quantidade) AS valor_total FROM produtos;
--
-- Histórico de um produto:
--   SELECT m.data_hora, m.tipo, m.quantidade, u.nome AS responsavel, m.observacao
--   FROM movimentacoes m JOIN usuarios u ON u.id = m.usuario_id
--   WHERE m.produto_id = ? ORDER BY m.data_hora DESC;
