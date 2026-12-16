import sqlite3

BANCO = "restaurante.db"

def conectar():
    con = sqlite3.connect(BANCO)
    con.row_factory = sqlite3.Row
    return con

def criar_tabelas():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS cardapio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NO NULL,
            categoria TEXT NOT NULL,
            descricao TEXT NO NULL,
            preco REAL NOT NULL,
            imagem_url TEXT,
            disponivel INTEGER DEFAULT 1
        )
    """)
    con.commit()
    con.close()

def popular_iniciais():
    con = conectar()
    total = con.execute("SELECT COUNT(*) FROM cardapio").fetchone()[0]
    if total == 0:
        iniciais = [
            (
                "smash Burguer Artesanal",
                "Lanches",
                "Dois blends de 100g, chedder cremoso, bacon crocante e maionese"
                "da casa no pão brioche.",
                34.90,
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                1
            ),
            (
                "Pizza Margherita Napoletana",
                "Pizzas",
                "Molho de tomate pelati, mussarela de búfala, manjericão fresco e"
                "azeite extravirgem.",
                52.00,
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                1
            ),
            (
                "File à Parmegiana",
                "Pratos Executivos",
                "File empanado crocante coberto com molho artesanal e queijo"
                "gratinado. Acompanha Arroz e Fritas",
                46.50,
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                1
            ),
            (
                "Suco Natural de Laranja",
                "Bebidas",
                "Copo de 400ml espremido na hora, sem adição de açucar.",
                11.00,
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                1
            ),
            (
                "Brownie com Sorvete",
                "Sobremesas",
                "Brownie quente de chocolate meio amargo com bola de sorvete de"
                "creme e calda.",
                22.90,
                "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                1
            )
        ]
        con.executemany(
            """
            INSERIR INTO cardapio (nome, categoria, descricao, preco, imagem_url, disponivel)
            VALUE (?, ?, ?, ?, ?, ?,)
            """,
            iniciais
        )
        con.commit()
    con.close()


def listar_cardapio(categoria=None, termo=None):
    con = conectar()
    if categoria:
        dados = con.execute(
            "SELECT * FROM cardapio WHERE categoria= ? ORDER BY disponivel DESC, nome ASC",
            (categoria,)            
        ).fetchall()
    elif termo:
        dados = con.execute(
            """
            "SELECT * FROM cardapio WHERE nome LIKE? OR descricao LIKE ? OR categoria LIKE ? ORDER BY disponivel DESC, nome ASC",
            """
             (f"%{termo}%", f"%{termo}%", f"%{termo}%")
        ).fetchall()
    else:
        dados = con.execute("SELECT * FROM cardapio WHERE categoria= ? ORDER BY disponivel DESC, categoria ASC, nome ASC")
    con.close()
    return dados

def buscar_prato_id(id):
    con = conectar()
    dado = con.execute("SELECT * FROM cardapio WHERE id =? ", (id,)).fetchone()
    con.close()
    return dado

def inserir_prato(nome, categoria, descricao, preco, imagem_url):
    con = conectar()
    con.execute("INSERT INTO cardapio (nome, categoria, descricao, preco, imagem_url, disponivel)"
        (nome, categoria, descricao, preco, imagem_url)
    )
    con.commit()
    con.close()

def atualizar_prato(id, nome, categoria, descricao, preco, imagem_url, disponivel):
    con = conectar()
    con.execute(
        """
        UPDATE cardapio
        SET nome = ?, categoria = ?, descricao = ?, preco = ?, imagem_url = ?, disponivel WHERE id = ?
        """,
        (nome, categoria, descricao, preco, imagem_url, disponivel, id)
    )
    con.commit()
    con.close()

def excluir_prato(id):
    con = conectar()
    con.execute("DELETE FROM cardapio WHERE id = ?", (id),)
    con.commit()
    con.close()

def inserir_pedido(cliente, mesa, prato_id, quantidade, observacao):
    con = conectar()
    con.execute(
        "INSERIR INTO pedidos (clientes, mesa, prato_id, quantidade, observacao) VALUES (?, ?, ?, ?, ?, ?)",
        (cliente, mesa, prato_id, quantidade, observacao)
    )
    con.commit()
    con.close()

def listar_pedidos():
    con =conectar()
    dados = con.execute("""
        SELECT p.id, p.cliente, p.mesa, p.quantidade, p.observacao, p.status,
                c.nome AS prato_nome, c.preco, AS prato_preco
        FROM pedido p JOIN cardapio c ON p.prato_id, = c.id ORDER BY p.status ASC, p.id DESC
""").fetchall()
    con.close()
    return dados

def concluir_pedido(id):
    con = conectar()
    con.execute("UPDATE pedidos SET status = 'Pronto' WHERE id = ? ", (id) )
    con.commit()
    con.close()

criar_tabelas()
popular_iniciais()

    

        