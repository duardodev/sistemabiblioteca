# Plano de Testes — Sistema de Biblioteca

## 1. Escopo
Este plano cobre as funcionalidades principais do sistema legado de biblioteca:
- Cadastro, busca e remoção de livros (`livros.py`)
- Cadastro e consulta de usuários (`usuarios.py`)
- Regras de empréstimo, limite por usuário, devolução e cálculo de multa (`emprestimos.py`)
- Relatórios de atrasos, ranking e taxa de ocupação (`relatorios.py`)
- Persistência em JSON (`storage.py`)
- Endpoints da API HTTP e interface web (`web.py`)

Ficam fora de escopo testes de carga/estresse e interface terminal interativa (`main.py` via `input()`).

## 2. Estratégia de Testes
- **Testes Unitários:** validação isolada de funções de negócio (`cadastrar_livro`, `cadastrar_usuario`, `emprestar`, `devolver`, `calcular_multa`, `taxa_ocupacao`, `livros_mais_emprestados`).
- **Testes de Integração:** fluxo completo envolvendo múltiplos módulos (ex.: `emprestar` → `storage.salvar` → `storage.carregar`, e chamadas HTTP na API em `web.py`).
- **Caixa-Preta:** testes baseados nos requisitos e regras esperadas (limites, entradas inválidas, e-mail sem `@`, busca por título), sem depender da implementação interna.
- **Caixa-Branca:** testes desenhados a partir da análise dos desvios e condições do código (ex.: condição `>` em `LIMITE_EMPRESTIMOS`, `+ 1` em `calcular_multa`, ausência de checagem de estoque `disponiveis <= 0`, divisão por zero em `taxa_ocupacao`).

## 3. Casos de Teste (Estado Inicial — Antes das Correções)

| ID | Tipo / Técnica | Descrição | Entrada | Resultado Esperado | Resultado Obtido (Antes) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CT-01 | Unitário / Caixa-preta | Cadastrar livro válido | `titulo="Dom Casmurro"`, `autor="Machado"`, `ano=1899`, `copias=2` | Livro criado com `id=1` e `disponiveis=2` | Passa: livro criado corretamente |
| CT-02 | Unitário / Caixa-preta | Buscar livro ignorando maiúsculas | Livro `"Dom Casmurro"`, busca `termo="dom"` | Retornar lista com `"Dom Casmurro"` | **Falha:** retorna `[]` (busca case-sensitive) |
| CT-03 | Unitário / Caixa-preta | Cadastrar usuário com e-mail inválido | `nome="Ana"`, `email="ana.com"` | Lançar `ValueError("Email invalido")` | Passa: exceção lançada |
| CT-04 | Unitário / Caixa-branca | Emprestar livro sem cópias disponíveis | Livro com `copias=1`, 2 empréstimos seguidos | Bloquear o 2º empréstimo com `ValueError` | **Falha:** permite emprestar e `disponiveis` fica `-1` |
| CT-05 | Unitário / Caixa-branca | Respeitar limite de 3 empréstimos ativos | 1 usuário tentando 4 empréstimos seguidos | Bloquear o 4º empréstimo com `ValueError` | **Falha:** permite 4 empréstimos (usa `>` em vez de `>=`) |
| CT-06 | Unitário / Caixa-branca | Repor cópia disponível na devolução | Empréstimo de livro com `copias=1`, depois `devolver()` | `disponiveis` voltar de `0` para `1` | **Falha:** `disponiveis` permanece `0` |
| CT-07 | Unitário / Caixa-branca | Calcular multa por 1 dia de atraso | Devolução 1 dia após `data_prevista` | Multa de `R$ 0,50` (`1 * 0.5`) | **Falha:** cobra `R$ 1,00` (soma `+ 1` nos dias) |
| CT-08 | Unitário / Caixa-preta | Taxa de ocupação com acervo vazio | `LIVROS = []`, chamar `taxa_ocupacao()` | Retornar `0.0` sem erro | **Falha:** lança `ZeroDivisionError` |
| CT-09 | Integração / Caixa-branca | Persistir e recarregar dados no Linux | `storage.salvar()` e `storage.carregar()` | Salvar em `dados/biblioteca.json` e restaurar listas | **Falha:** cria arquivo `dados\biblioteca.json` na raiz |
| CT-10 | Integração / API Web | Consultar e cadastrar livro via API (`web.py`) | `POST /api/livros` e `GET /api/livros` | Status `201` e `200` com JSON do livro | Passa: retorna JSON esperado |
