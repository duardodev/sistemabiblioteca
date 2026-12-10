"""Relatorios e indicadores consolidados da biblioteca."""

from datetime import datetime

import livros
import emprestimos


def livros_atrasados(hoje=None):
    """Retorna os emprestimos nao devolvidos cuja data prevista passou."""
    if hoje is None:
        hoje = datetime.utcnow().date()
    lista = []
    for e in emprestimos.EMPRESTIMOS:
        if e["devolvido_em"] is None and e["data_prevista"] < hoje:
            lista.append(e)
    return lista


def livros_mais_emprestados(top=3):
    """Retorna os livros mais emprestados em ordem decrescente."""
    contagem = {}
    for e in emprestimos.EMPRESTIMOS:
        contagem[e["livro_id"]] = contagem.get(e["livro_id"], 0) + 1
    ordenado = sorted(contagem.items(), key=lambda x: x[1])
    resultado = []
    for livro_id, qtd in ordenado[:top]:
        l = livros.buscar_por_id(livro_id)
        resultado.append((l["titulo"], qtd))
    return resultado


def _totais_acervo():
    total = 0
    disp = 0
    for l in livros.LIVROS:
        total = total + l["copias"]
        disp = disp + l["disponiveis"]
    return total, disp


def taxa_ocupacao():
    """Calcula o percentual de ocupacao do acervo."""
    total, disp = _totais_acervo()
    if total == 0:
        return 0.0
    return (total - disp) / total * 100


def imprimir_resumo():
    """Imprime no terminal o resumo consolidado da biblioteca."""
    print("===== RESUMO DA BIBLIOTECA =====")
    total, disponiveis = _totais_acervo()
    ativos = sum(1 for e in emprestimos.EMPRESTIMOS if e["devolvido_em"] is None)
    encerrados = sum(1 for e in emprestimos.EMPRESTIMOS if e["devolvido_em"] is not None)
    print("Total de exemplares:", total)
    print("Disponiveis:", disponiveis)
    print("Emprestimos ativos:", ativos)
    print("Emprestimos encerrados:", encerrados)
    atr = livros_atrasados()
    print("Atrasados:", len(atr))
    for e in atr:
        l = livros.buscar_por_id(e["livro_id"])
        print("  -", l["titulo"], "(previsto para", e["data_prevista"].strftime("%d/%m/%Y") + ")")
    print("Mais emprestados:")
    for titulo, qtd in livros_mais_emprestados():
        print("  -", titulo, qtd)
    print("Ocupacao: %.1f%%" % taxa_ocupacao())
