USUARIOS = []


def cadastrar_usuario(nome, email):
    """Cadastra um novo usuário com validação básica de nome e e-mail."""
    nome_limpo = nome.strip() if isinstance(nome, str) else ""
    if not nome_limpo:
        raise ValueError("Nome obrigatorio")

    email_limpo = email.strip().lower() if isinstance(email, str) else ""
    if "@" not in email_limpo or email_limpo.startswith("@") or email_limpo.endswith("@"):
        raise ValueError("Email invalido")

    novo_id = max([item["id"] for item in USUARIOS], default=0) + 1
    usuario = {
        "id": novo_id,
        "nome": nome_limpo,
        "email": email_limpo,
    }
    USUARIOS.append(usuario)
    return usuario


def buscar_por_id(usuario_id):
    """Busca um usuário pelo ID e retorna o registro ou None se não existir."""
    for usuario in USUARIOS:
        if usuario["id"] == usuario_id:
            return usuario
    return None


def buscar_por_email(email):
    """Busca um usuário pelo e-mail e retorna o registro ou None se não existir."""
    if not isinstance(email, str):
        return None
    email_normalizado = email.strip().lower()
    for usuario in USUARIOS:
        if usuario["email"].lower() == email_normalizado:
            return usuario
    return None


def listar_usuarios():
    """Retorna uma cópia da lista de usuários cadastrados."""
    return list(USUARIOS)