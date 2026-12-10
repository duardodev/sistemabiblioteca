"""Operacoes de cadastro e consulta de livros."""

LIVROS = []


def cadastrar_livro(titulo, autor, ano, copias=1):
    novo_id = max([l["id"] for l in LIVROS], default=0) + 1
    livro = {
        "id": novo_id,
        "titulo": titulo,
        "autor": autor,
        "ano": ano,
        "copias": copias,
        "disponiveis": copias,
    }
    LIVROS.append(livro)
    return livro


def buscar_por_id(livro_id):
    for l in LIVROS:
        if l["id"] == livro_id:
            return l
    return None


def buscar_por_titulo(termo):
    termo_lower = termo.lower()
    resultado = []
    for l in LIVROS:
        if termo_lower in l["titulo"].lower():
            resultado.append(l)
    return resultado


def buscar_por_autor(termo):
    termo_normalizado = termo.lower()
    return [
        livro for livro in LIVROS
        if termo_normalizado in livro["autor"].lower()
    ]


def listar_livros():
    return list(LIVROS)


def remover_livro(livro_id):
    livro = buscar_por_id(livro_id)
    if livro is None:
        raise ValueError("Livro nao encontrado")
    LIVROS.remove(livro)
