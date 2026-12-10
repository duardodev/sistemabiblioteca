from datetime import datetime, timezone

import emprestimos
import livros


def livros_atrasados(hoje=None):
    """Retorna os empréstimos não devolvidos cuja data prevista já passou."""
    if hoje is None:
        hoje = datetime.now(timezone.utc).date()
    lista = []
    for emp in emprestimos.EMPRESTIMOS:
        if emp["devolvido_em"] is None and emp["data_prevista"] < hoje:
            lista.append(emp)
    return lista


def _contar_emprestimos_por_livro():
    """Agrupa a quantidade total de empréstimos por ID de livro."""
    contagem = {}
    for emp in emprestimos.EMPRESTIMOS:
        livro_id = emp["livro_id"]
        contagem[livro_id] = contagem.get(livro_id, 0) + 1
    return contagem


def livros_mais_emprestados(top=3):
    """Retorna os títulos mais emprestados ordenados da maior para a menor quantidade."""
    contagem = _contar_emprestimos_por_livro()
    ordenado = sorted(contagem.items(), key=lambda item: item[1], reverse=True)
    resultado = []
    for livro_id, qtd in ordenado[:top]:
        livro = livros.buscar_por_id(livro_id)
        titulo = livro["titulo"] if livro is not None else f"Livro #{livro_id}"
        resultado.append((titulo, qtd))
    return resultado


def _totais_acervo():
    """Calcula o total de cópias e a quantidade disponível no acervo."""
    total = 0
    disponiveis = 0
    for livro in livros.LIVROS:
        total += livro["copias"]
        disponiveis += livro["disponiveis"]
    return total, disponiveis


def taxa_ocupacao():
    """Calcula o percentual de exemplares emprestados em relação ao total."""
    total, disponiveis = _totais_acervo()
    if total == 0:
        return 0.0
    return (total - disponiveis) / total * 100


def _contar_emprestimos_por_status():
    """Conta empréstimos ativos e encerrados."""
    ativos = 0
    encerrados = 0
    for emp in emprestimos.EMPRESTIMOS:
        if emp["devolvido_em"] is None:
            ativos += 1
        else:
            encerrados += 1
    return ativos, encerrados


def gerar_resumo_dados(hoje=None, top=3):
    """Retorna um dicionário consolidado com os principais indicadores da biblioteca."""
    total_exemplares, disponiveis = _totais_acervo()
    ativos, encerrados = _contar_emprestimos_por_status()
    atrasados = livros_atrasados(hoje=hoje)
    mais_emprestados = livros_mais_emprestados(top=top)
    ocupacao = taxa_ocupacao()
    return {
        "total_exemplares": total_exemplares,
        "disponiveis": disponiveis,
        "emprestimos_ativos": ativos,
        "emprestimos_encerrados": encerrados,
        "atrasados": atrasados,
        "mais_emprestados": mais_emprestados,
        "taxa_ocupacao": ocupacao,
    }


def imprimir_resumo():
    """Imprime no terminal o resumo geral do acervo e dos empréstimos."""
    dados = gerar_resumo_dados()
    print("===== RESUMO DA BIBLIOTECA =====")
    print("Total de exemplares:", dados["total_exemplares"])
    print("Disponiveis:", dados["disponiveis"])
    print("Emprestimos ativos:", dados["emprestimos_ativos"])
    print("Emprestimos encerrados:", dados["emprestimos_encerrados"])
    print("Atrasados:", len(dados["atrasados"]))
    for emp in dados["atrasados"]:
        livro = livros.buscar_por_id(emp["livro_id"])
        titulo = livro["titulo"] if livro is not None else f"Livro #{emp['livro_id']}"
        print(
            "  -",
            titulo,
            "(previsto para",
            emp["data_prevista"].strftime("%d/%m/%Y") + ")",
        )
    print("Mais emprestados:")
    for titulo, qtd in dados["mais_emprestados"]:
        print("  -", titulo, qtd)
    print("Ocupacao: %.1f%%" % dados["taxa_ocupacao"])