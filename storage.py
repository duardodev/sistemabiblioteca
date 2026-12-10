import json
import os
from datetime import datetime

import emprestimos
import livros
import usuarios

ARQUIVO = os.path.join("dados", "biblioteca.json")
FORMATO_DATA = "%d/%m/%Y"


def _data_para_texto(data):
    """Converte um objeto date para texto no formato configurado ou None."""
    if data is None:
        return None
    return data.strftime(FORMATO_DATA)


def _texto_para_data(texto):
    """Converte um texto de data para objeto date ou None se vazio/nulo."""
    if texto is None:
        return None
    return datetime.strptime(texto, FORMATO_DATA).date()


def salvar():
    """Persiste livros, usuários e empréstimos no arquivo JSON de dados."""
    pasta = os.path.dirname(ARQUIVO)
    if pasta:
        os.makedirs(pasta, exist_ok=True)

    dados = {
        "livros": livros.LIVROS,
        "usuarios": usuarios.USUARIOS,
        "emprestimos": [],
    }
    for emp in emprestimos.EMPRESTIMOS:
        copia_emp = dict(emp)
        copia_emp["data_emprestimo"] = _data_para_texto(emp["data_emprestimo"])
        copia_emp["data_prevista"] = _data_para_texto(emp["data_prevista"])
        copia_emp["devolvido_em"] = _data_para_texto(emp["devolvido_em"])
        dados["emprestimos"].append(copia_emp)

    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=2, ensure_ascii=False)


def carregar():
    """Carrega livros, usuários e empréstimos do arquivo JSON, se existir."""
    try:
        with open(ARQUIVO, encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except FileNotFoundError:
        return

    livros.LIVROS[:] = dados.get("livros", [])
    usuarios.USUARIOS[:] = dados.get("usuarios", [])
    emprestimos.EMPRESTIMOS.clear()

    for emp in dados.get("emprestimos", []):
        registro = dict(emp)
        registro["data_emprestimo"] = _texto_para_data(registro.get("data_emprestimo"))
        registro["data_prevista"] = _texto_para_data(registro.get("data_prevista"))
        registro["devolvido_em"] = _texto_para_data(registro.get("devolvido_em"))
        emprestimos.EMPRESTIMOS.append(registro)