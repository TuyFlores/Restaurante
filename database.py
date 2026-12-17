import sqlite3

BANCO = "restaurante.db"


def conectar():
    con = sqlite3.connect(BANCO)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON;")
    return con


def criar_tabelas():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS cardapio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descricao TEXT NOT NULL,
            preco REAL NOT NULL,
            imagem_url TEXT,
            disponivel INTEGER DEFAULT 1
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            mesa TEXT NOT NULL,
            prato_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            observacao TEXT,
            status TEXT DEFAULT 'Em preparo',
            FOREIGN KEY (prato_id) REFERENCES cardapio(id)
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
                "Boscaiolla",
                "Pizzas",
                "Molho de tomate pelati, muçarela ou búfala, cogumelos e algum tipo de carne curada ou fresca, como linguiça ou panceta.",
                64.90,
                "IMG/boscaiola.png",
                1,
            ),
            (
                "Margherita",
                "Pizzas",
                "Molho de tomate pelati, mussarela de búfala, manjericão fresco e azeite extravirgem.",
                52.00,
                "IMG/margherita.jpg",
                1,
            ),
            (
                "Quattro Stagi",
                "Pizzas",
                "Base de molho de tomate e queijo muçarela, dividida em quatro partes com alcachofra, presunto cozido, cogumelos e azeitonas pretas.",
                46.50,
                "IMG/quattrostagi.png",
                1,
            ),
            (
                "Quattro Formaggi",
                "Pizzas",
                "Combinação de quatro tipos de queijo derretidos sobre a massa, geralmente muçarela, gorgonzola, parmesão e provolone.",
                55.00,
                "IMG/quattrofor.jpg",
                1,
            ),
            (
                "Espumante Lambrusco",
                "Bebidas",
                "Espumante italiano de uvas Lambrusco com notas de frutas vermelhas e aroma frutado.",
                85.00,
                "IMG/Espumante.png",
                1,
            ),
            (
                "Aperol",
                "Bebidas",
                "Bebida italiana de sabor cítrico, preparada com laranja, ervas e especiarias, em uma versão refrescante sem álcool.",
                25.00,
                "IMG/Aperol.jpg",
                1,
            ),
            (
                "Verdicchio",
                "Bebidas",
                "Vinho branco italiano com notas cítricas, aromas florais e um toque refrescante e mineral.",
                200.00,
                "IMG/Verdicchio.jpg",
                1,
            ),
            (
                "Soda Italiana",
                "Bebidas",
                "Bebida refrescante preparada com água com gás, xarope de frutas, gelo e um toque de limão.",
                22.00,
                "IMG/Soda.jpg",
                1,
            ),
            (
                "Limonada",
                "Bebidas",
                "Bebida refrescante preparada com limão siciliano, água com gás, açúcar e gelo.",
                15.00,
                "IMG/Limonada.jpg",
                1,
            ),
            (
                "Tiramisu",
                "Sobremesas",
                "Sobremesa italiana preparada com biscoitos embebidos em café, creme de mascarpone e cacau em pó.",
                35.00,
                "IMG/Tiramisu.webp",
                1,
            ),
            (
                "Gelato Limone",
                "Sobremesas",
                "Sorvete italiano cremoso e refrescante, preparado com limão siciliano, leite, açúcar e um toque cítrico.",
                30.00,
                "IMG/Limone.jpg",
                1,
            ),
            (
                "Gelato Cioccolato",
                "Sobremesas",
                "Sorvete italiano cremoso, preparado com chocolate, leite, açúcar e cacau.",
                30.00,
                "IMG/Cioccolato.jpg",
                1,
            ),
            (
                "Gelato Nocciola e gianduia",
                "Sobremesas",
                "Gelato italiano cremoso, preparado com avelãs selecionadas, chocolate e pasta de gianduia.",
                30.00,
                "IMG/Nocciola.jpg",
                1,
            ),
        ]
        con.executemany(
            """
            INSERT INTO cardapio (nome, categoria, descricao, preco, imagem_url, disponivel)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            iniciais,
        )
        con.commit()
    con.close()


# --- CRUD CARDÁPIO ---
def listar_cardapio(categoria=None, termo=None):
    con = conectar()
    filtros = []
    parametros = []

    if categoria:
        filtros.append("categoria = ?")
        parametros.append(categoria)

    if termo:
        filtros.append("(nome LIKE ? OR descricao LIKE ? OR categoria LIKE ?)")
        like = f"%{termo}%"
        parametros.extend([like, like, like])

    sql = "SELECT * FROM cardapio"
    if filtros:
        sql += " WHERE " + " AND ".join(filtros)
    sql += " ORDER BY disponivel DESC, categoria ASC, nome ASC"

    dados = con.execute(sql, parametros).fetchall()
    con.close()
    return dados


def buscar_prato_id(id):
    con = conectar()
    dado = con.execute("SELECT * FROM cardapio WHERE id = ?", (id,)).fetchone()
    con.close()
    return dado


def inserir_prato(nome, categoria, descricao, preco, imagem_url):
    con = conectar()
    con.execute(
        "INSERT INTO cardapio (nome, categoria, descricao, preco, imagem_url, disponivel) VALUES (?, ?, ?, ?, ?, 1)",
        (nome, categoria, descricao, preco, imagem_url),
    )
    con.commit()
    con.close()


def atualizar_prato(id, nome, categoria, descricao, preco, imagem_url, disponivel):
    con = conectar()
    con.execute(
        """
        UPDATE cardapio
        SET nome = ?, categoria = ?, descricao = ?, preco = ?, imagem_url = ?, disponivel = ?
        WHERE id = ?
        """,
        (nome, categoria, descricao, preco, imagem_url, disponivel, id),
    )
    con.commit()
    con.close()


def excluir_prato(id):
    con = conectar()
    con.execute("DELETE FROM cardapio WHERE id = ?", (id,))
    con.commit()
    con.close()


# --- PEDIDOS / COZINHA ---
def inserir_pedido(cliente, mesa, prato_id, quantidade, observacao):
    con = conectar()
    con.execute(
        "INSERT INTO pedidos (cliente, mesa, prato_id, quantidade, observacao) VALUES (?, ?, ?, ?, ?)",
        (cliente, mesa, prato_id, quantidade, observacao),
    )
    con.commit()
    con.close()


def listar_pedidos():
    con = conectar()
    dados = con.execute("""
        SELECT p.id, p.cliente, p.mesa, p.quantidade, p.observacao, p.status,
               c.nome AS prato_nome, c.preco AS prato_preco
        FROM pedidos p
        JOIN cardapio c ON p.prato_id = c.id
        ORDER BY p.status ASC, p.id DESC
    """).fetchall()
    con.close()
    return dados


def concluir_pedido(id):
    con = conectar()
    con.execute("UPDATE pedidos SET status = 'Pronto' WHERE id = ?", (id,))
    con.commit()
    con.close()


if __name__ == "__main__":
    criar_tabelas()
    popular_iniciais()
