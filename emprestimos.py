from datetime import date, timedelta

import livros
import usuarios

EMPRESTIMOS = []

PRAZO_DIAS = 14
LIMITE_EMPRESTIMOS = 3
MULTA_POR_DIA = 0.5


def emprestimos_ativos_do_usuario(usuario_id):
    """Retorna os empréstimos ainda não devolvidos de um usuário."""
    return [
        e for e in EMPRESTIMOS
        if e["usuario_id"] == usuario_id and e["devolvido_em"] is None
    ]


def _buscar_emprestimo_por_id(emprestimo_id):
    """Busca um empréstimo pelo ID e retorna o registro ou None."""
    for e in EMPRESTIMOS:
        if e["id"] == emprestimo_id:
            return e
    return None


def filtrar_emprestimos(status="todos", usuario_id=None):
    """Filtra empréstimos por status ('todos', 'ativos', 'devolvidos') e usuário."""
    status_validos = ("todos", "ativos", "devolvidos")
    if status not in status_validos:
        raise ValueError("Status de emprestimo invalido")

    resultado = []
    for emp in EMPRESTIMOS:
        if usuario_id is not None and emp["usuario_id"] != usuario_id:
            continue
        if status == "ativos" and emp["devolvido_em"] is not None:
            continue
        if status == "devolvidos" and emp["devolvido_em"] is None:
            continue
        resultado.append(emp)
    return resultado


def emprestar(usuario_id, livro_id, data=None):
    """Registra um novo empréstimo com prazo padrão e atualiza exemplares disponíveis."""
    if data is None:
        data = date.today()
    u = usuarios.buscar_por_id(usuario_id)
    if u is None:
        raise ValueError("Usuario nao encontrado")
    l = livros.buscar_por_id(livro_id)
    if l is None:
        raise ValueError("Livro nao encontrado")
    if l["disponiveis"] <= 0:
        raise ValueError("Livro sem copias disponiveis")
    if len(emprestimos_ativos_do_usuario(usuario_id)) >= LIMITE_EMPRESTIMOS:
        raise ValueError("Limite de emprestimos atingido")
    if l["disponiveis"] <= 0:
        raise ValueError("Sem exemplares disponiveis")

    l["disponiveis"] = l["disponiveis"] - 1
    novo_id = max([e["id"] for e in EMPRESTIMOS], default=0) + 1
    emp = {
        "id": novo_id,
        "usuario_id": usuario_id,
        "livro_id": livro_id,
        "data_emprestimo": data,
        "data_prevista": data + timedelta(days=PRAZO_DIAS),
        "devolvido_em": None,
    }
    EMPRESTIMOS.append(emp)
    return emp


def calcular_multa(emp, data_devolucao):
    """Calcula a multa por atraso com base na diferença de dias após a data prevista."""
    if data_devolucao > emp["data_prevista"]:
        dias = (data_devolucao - emp["data_prevista"]).days
        return dias * MULTA_POR_DIA
    return 0.0


def devolver(emprestimo_id, data=None):
    """Registra a devolução de um empréstimo, repõe o exemplar e retorna a multa."""
    if data is None:
        data = date.today()
    for e in EMPRESTIMOS:
        if e["id"] == emprestimo_id:
            if e["devolvido_em"] is not None:
                raise ValueError("Emprestimo ja devolvido")
            e["devolvido_em"] = data
            l = livros.buscar_por_id(e["livro_id"])
            if l is not None:
                l["disponiveis"] += 1
            return calcular_multa(e, data)
    raise ValueError("Emprestimo nao encontrado")
