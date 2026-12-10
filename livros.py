LIVROS = []


def cadastrar_livro(titulo, autor, ano, copias=1):
    """Cadastra um novo livro no acervo e retorna o registro criado."""
    if copias < 0:
        raise ValueError("Numero de copias nao pode ser negativo")

    novo_id = max([item["id"] for item in LIVROS], default=0) + 1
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
    """Busca um livro pelo ID e retorna o registro ou None se não existir."""
    for livro in LIVROS:
        if livro["id"] == livro_id:
            return livro
    return None


def buscar_por_titulo(termo):
    """Busca livros cujo título contenha o termo informado (sem diferenciar maiúsculas/minúsculas)."""
    termo_normalizado = termo.lower()
    resultado = []
    for livro in LIVROS:
        if termo_normalizado in livro["titulo"].lower():
            resultado.append(livro)
    return resultado


def listar_livros():
    """Retorna uma cópia da lista de todos os livros cadastrados."""
    return list(LIVROS)


def filtrar_livros_disponiveis():
    """Retorna os livros que possuem ao menos um exemplar disponível."""
    return [livro for livro in LIVROS if livro["disponiveis"] > 0]


def remover_livro(livro_id):
    """Remove um livro do acervo pelo ID ou lança ValueError se não encontrado."""
    livro = buscar_por_id(livro_id)
    if livro is None:
        raise ValueError("Livro nao encontrado")
    LIVROS.remove(livro)