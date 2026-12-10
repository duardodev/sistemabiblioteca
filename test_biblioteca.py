import json
import os
import sys
import threading
import urllib.request
from datetime import date, timedelta
from http.server import HTTPServer

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import emprestimos
import livros
import relatorios
import usuarios
import web


@pytest.fixture(autouse=True)
def limpar_estado():
    livros.LIVROS.clear()
    usuarios.USUARIOS.clear()
    emprestimos.EMPRESTIMOS.clear()


def test_cadastrar_livro():
    livro = livros.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899, copias=2)
    assert livro["id"] == 1
    assert livro["disponiveis"] == 2
    assert len(livros.listar_livros()) == 1


def test_buscar_livro_case_insensitive():
    livros.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899)
    achados = livros.buscar_por_titulo("dom")
    assert len(achados) == 1
    assert achados[0]["titulo"] == "Dom Casmurro"


def test_buscar_livro_por_autor_case_insensitive():
    livros.cadastrar_livro("Dom Casmurro", "Machado de Assis", 1899)
    achados = livros.buscar_por_autor("machado")
    assert len(achados) == 1
    assert achados[0]["autor"] == "Machado de Assis"


def test_cadastrar_usuario_email_invalido():
    with pytest.raises(ValueError, match="Email invalido"):
        usuarios.cadastrar_usuario("Ana", "ana.sem.arroba")


def test_emprestar_sem_copias_disponiveis():
    u1 = usuarios.cadastrar_usuario("Ana", "ana@email.com")
    u2 = usuarios.cadastrar_usuario("Beto", "beto@email.com")
    livro = livros.cadastrar_livro("1984", "George Orwell", 1949, copias=1)

    emprestimos.emprestar(u1["id"], livro["id"], data=date(2026, 12, 1))
    with pytest.raises(ValueError):
        emprestimos.emprestar(u2["id"], livro["id"], data=date(2026, 12, 2))


def test_limite_emprestimos_por_usuario():
    u = usuarios.cadastrar_usuario("Carlos", "carlos@email.com")
    ids_livros = [
        livros.cadastrar_livro(f"Livro {i}", "Autor", 2020, copias=1)["id"]
        for i in range(4)
    ]

    for i in range(3):
        emprestimos.emprestar(u["id"], ids_livros[i], data=date(2026, 12, 1))

    with pytest.raises(ValueError, match="Limite"):
        emprestimos.emprestar(u["id"], ids_livros[3], data=date(2026, 12, 1))


def test_devolver_repoe_copia_disponivel():
    u = usuarios.cadastrar_usuario("Duda", "duda@email.com")
    livro = livros.cadastrar_livro("O Alienista", "Machado", 1882, copias=1)

    emp = emprestimos.emprestar(u["id"], livro["id"], data=date(2026, 12, 1))
    assert livro["disponiveis"] == 0

    emprestimos.devolver(emp["id"], data=date(2026, 12, 5))
    assert livro["disponiveis"] == 1


def test_calcular_multa_um_dia_atraso():
    emp = {"data_prevista": date(2026, 12, 10)}
    multa = emprestimos.calcular_multa(emp, date(2026, 12, 11))
    assert multa == pytest.approx(0.5)


def test_taxa_ocupacao_acervo_vazio():
    assert relatorios.taxa_ocupacao() == 0.0


def test_livros_mais_emprestados_ordem_decrescente():
    u = usuarios.cadastrar_usuario("Eva", "eva@email.com")
    l1 = livros.cadastrar_livro("Menos Emprestado", "Autor A", 2020, copias=5)
    l2 = livros.cadastrar_livro("Mais Emprestado", "Autor B", 2021, copias=5)

    emprestimos.emprestar(u["id"], l1["id"], data=date(2026, 12, 1))
    emprestimos.emprestar(u["id"], l2["id"], data=date(2026, 12, 1))
    emprestimos.emprestar(u["id"], l2["id"], data=date(2026, 12, 2))

    ranking = relatorios.livros_mais_emprestados(top=2)
    assert ranking[0] == ("Mais Emprestado", 2)


def test_api_web_cadastrar_e_listar_livro(monkeypatch):
    monkeypatch.setattr(web.storage, "salvar", lambda: None)
    servidor = HTTPServer(("127.0.0.1", 0), web.Handler)
    porta = servidor.server_address[1]
    thread = threading.Thread(target=servidor.serve_forever, daemon=True)
    thread.start()

    try:
        payload = json.dumps(
            {"titulo": "1984", "autor": "George Orwell", "ano": 1949, "copias": 2}
        ).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{porta}/api/livros",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 201
            criado = json.loads(resp.read().decode("utf-8"))
            assert criado["titulo"] == "1984"

        with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/livros") as resp:
            assert resp.status == 200
            lista = json.loads(resp.read().decode("utf-8"))
            assert len(lista) == 1
    finally:
        servidor.shutdown()
        servidor.server_close()
