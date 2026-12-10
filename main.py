import emprestimos
import livros
import relatorios
import storage
import usuarios


def _ler_inteiro(mensagem):
    """Lê um número inteiro do terminal e lança ValueError com mensagem clara se inválido."""
    valor = input(mensagem).strip()
    try:
        return int(valor)
    except ValueError as exc:
        raise ValueError("Digite um numero inteiro valido") from exc


def menu():
    """Exibe o menu principal no terminal e retorna a opção escolhida."""
    print()
    print("1 - Cadastrar livro")
    print("2 - Buscar livro por titulo")
    print("3 - Cadastrar usuario")
    print("4 - Emprestar livro")
    print("5 - Devolver livro")
    print("6 - Resumo")
    print("7 - Listar livros disponiveis")
    print("0 - Sair")
    return input("Opcao: ").strip()


def main():
    """Executa o loop principal da interface de linha de comando da biblioteca."""
    storage.carregar()
    while True:
        op = menu()
        try:
            if op == "1":
                titulo = input("Titulo: ")
                autor = input("Autor: ")
                ano = _ler_inteiro("Ano: ")
                copias = _ler_inteiro("Copias: ")
                livro = livros.cadastrar_livro(titulo, autor, ano, copias)
                print("Livro cadastrado com id", livro["id"])
            elif op == "2":
                termo = input("Titulo (ou parte): ")
                achados = livros.buscar_por_titulo(termo)
                if len(achados) == 0:
                    print("Nenhum livro encontrado")
                for livro in achados:
                    print(
                        livro["id"],
                        livro["titulo"],
                        "-",
                        livro["autor"],
                        "(",
                        livro["disponiveis"],
                        "/",
                        livro["copias"],
                        ")",
                    )
            elif op == "3":
                nome = input("Nome: ")
                email = input("Email: ")
                usuario = usuarios.cadastrar_usuario(nome, email)
                print("Usuario cadastrado com id", usuario["id"])
            elif op == "4":
                uid = _ler_inteiro("Id do usuario: ")
                lid = _ler_inteiro("Id do livro: ")
                emp = emprestimos.emprestar(uid, lid)
                print(
                    "Emprestimo",
                    emp["id"],
                    "devolver ate",
                    emp["data_prevista"].strftime("%d/%m/%Y"),
                )
            elif op == "5":
                eid = _ler_inteiro("Id do emprestimo: ")
                multa = emprestimos.devolver(eid)
                if multa > 0:
                    print("Multa: R$ %.2f" % multa)
                else:
                    print("Devolvido sem multa")
            elif op == "6":
                relatorios.imprimir_resumo()
            elif op == "7":
                disponiveis = livros.filtrar_livros_disponiveis()
                if len(disponiveis) == 0:
                    print("Nenhum livro disponivel no momento")
                for livro in disponiveis:
                    print(
                        livro["id"],
                        livro["titulo"],
                        "-",
                        livro["autor"],
                        "(",
                        livro["disponiveis"],
                        "disponiveis)",
                    )
            elif op == "0":
                storage.salvar()
                break
            else:
                print("Opcao invalida")
        except ValueError as erro:
            print("Erro:", erro)


if __name__ == "__main__":
    main()