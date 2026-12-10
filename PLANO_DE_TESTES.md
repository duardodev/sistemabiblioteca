# Plano de Testes — Sistema de Biblioteca

**Projeto:** Resgate de um Sistema Legado (Teste e Manutenção de Software)
**Responsável (Líder de QA e Automação):** Deivit Eduardo
**Equipe:** Deivit Eduardo, Saulo, Fernando
**Versão do sistema testada:** commit `88165ed` (estado inicial, antes de qualquer correção)

---

## 1. Objetivo

Verificar se o sistema de biblioteca cumpre suas regras de negócio, encontrar e registrar os defeitos como issues no GitHub e transformar os casos de teste em uma suíte automatizada (PyTest) que sirva de teste de regressão para todas as manutenções.

## 2. Escopo

**Dentro do escopo**

| Módulo | O que será testado |
|---|---|
| `livros.py` | Cadastro, busca por id, busca por título, remoção |
| `usuarios.py` | Cadastro com validação de nome e e-mail, busca por id |
| `emprestimos.py` | Empréstimo, limite por usuário, estoque, devolução, cálculo de multa |
| `relatorios.py` | Livros atrasados, mais emprestados, taxa de ocupação, resumo |
| `storage.py` | Salvar e carregar os dados em JSON |
| `web.py` (API) | Rotas principais da API JSON (teste com Postman) |

**Fora do escopo**

- Menu de terminal (`main.py`): só lê entradas e chama os módulos acima, que já são testados.
- Aparência da interface web (`static/`): o foco é a lógica e a API.
- Testes de desempenho, carga e segurança.

## 3. Estratégia

| Tipo | Como será aplicado neste projeto |
|---|---|
| **Unitário** | Cada função de `livros`, `usuarios`, `emprestimos` e `relatorios` testada isoladamente com PyTest. |
| **Integração** | Fluxos que passam por vários módulos: cadastrar livro + usuário → emprestar → devolver → conferir estoque e relatório; salvar e carregar com `storage`. |
| **Caixa-preta** | Casos criados a partir das regras do README (prazo de 14 dias, limite de 3 empréstimos, multa de R$ 0,50 por dia), sem olhar o código. Inclui a API testada pelo Postman. |
| **Caixa-branca** | Casos criados lendo o código para cobrir condições de borda: o `>` do limite, o `+ 1` da multa, a divisão por `total` na ocupação e a ordenação dos mais emprestados. A cobertura é medida com `pytest-cov`. |
| **Regressão** | A suíte inteira roda a cada push e pull request no GitHub Actions. Nenhum PR entra na `main` com testes falhando. |

**Técnicas de projeto de casos:** partição de equivalência (e-mail válido e inválido), análise de valor-limite (3º e 4º empréstimo; devolução no dia do prazo e 1 dia depois) e teste de fluxo (empréstimo → devolução).

## 4. Ambiente

- Python 3.12 (o mesmo do CI); o sistema exige 3.10 ou superior.
- `pytest` e `pytest-cov`.
- Postman, para os testes da API (`python web.py` em `http://localhost:8000`).
- GitHub Actions (`.github/workflows/tests.yml`), rodando em `ubuntu-latest`.

**Cuidados na automação**

- Os dados ficam em listas globais (`LIVROS`, `USUARIOS`, `EMPRESTIMOS`). Uma fixture no `conftest.py` limpa as três antes de cada teste.
- Nos testes de `storage`, o caminho do arquivo é trocado por uma pasta temporária (`tmp_path` + `monkeypatch`).
- As datas são passadas explicitamente (`data=date(...)`), para os testes não dependerem do dia em que rodam.

## 5. Critérios

- **Entrada:** sistema clonado e ambiente instalado; números iniciais (testes, cobertura e bugs) registrados.
- **Aprovação de um caso:** o resultado obtido é igual ao resultado esperado.
- **Saída:** todos os casos automatizados passando no CI; todos os defeitos de gravidade alta corrigidos ou com justificativa registrada na issue.

**Gravidade dos defeitos**

| Gravidade | Critério |
|---|---|
| Alta | Corrompe dados, derruba o programa ou quebra uma regra de negócio central |
| Média | Resultado errado em relatório ou valor, sem corromper dados |
| Baixa | Problema de usabilidade, compatibilidade ou padrão de código |

## 6. Casos de teste

O **resultado obtido** foi registrado no estado inicial do sistema (commit `88165ed`). Depois das correções, a coluna "Status final" é atualizada.

| ID | Módulo | Tipo | Descrição | Entrada | Resultado esperado | Resultado obtido (antes) | Status | Issue |
|---|---|---|---|---|---|---|---|---|
| CT01 | usuarios | Unitário / caixa-preta | Cadastro com nome vazio | `cadastrar_usuario("", "a@x.com")` | `ValueError("Nome obrigatorio")` | `ValueError("Nome obrigatorio")` | ✅ Passou | — |
| CT02 | usuarios | Unitário / caixa-preta | Cadastro com e-mail sem `@` | `cadastrar_usuario("Ana", "anaemail.com")` | `ValueError("Email invalido")` | `ValueError("Email invalido")` | ✅ Passou | — |
| CT03 | emprestimos | Unitário / valor-limite | Limite de 3 empréstimos por usuário | Usuário com 3 empréstimos ativos pede o 4º | `ValueError("Limite de emprestimos atingido")` | 4º empréstimo aceito (condição usa `>` em vez de `>=`) | ❌ Falhou | #1 |
| CT04 | emprestimos | Unitário / caixa-preta | Empréstimo sem cópia disponível | Livro com 1 cópia emprestado 4 vezes | Erro ao emprestar sem cópia; `disponiveis` nunca abaixo de 0 | Todos aceitos; `disponiveis = -3` | ❌ Falhou | — |
| CT05 | emprestimos | Integração | Devolução devolve a cópia ao estoque | Livro com 1 cópia → emprestar → devolver | `disponiveis` volta para 1 | `disponiveis` continua 0 | ❌ Falhou | — |
| CT06 | emprestimos | Unitário / valor-limite | Multa com 1 dia de atraso | Empréstimo em 01/01/2026, devolução em 16/01/2026 (prazo 15/01) | Multa de R$ 0,50 | Multa de R$ 1,00 (soma `+ 1` dia) | ❌ Falhou | — |
| CT07 | emprestimos | Unitário / valor-limite | Devolução no dia do prazo | Devolução exatamente em `data_prevista` | Multa de R$ 0,00 | R$ 0,00 | ✅ Passou | — |
| CT08 | emprestimos | Unitário | Devolver o mesmo empréstimo duas vezes | `devolver(id)` chamado 2 vezes | `ValueError("Emprestimo ja devolvido")` | `ValueError("Emprestimo ja devolvido")` | ✅ Passou | — |
| CT09 | relatorios | Unitário / caixa-branca | Ordem dos mais emprestados | Livro B emprestado 3 vezes, livro A 1 vez; `top=1` | `[("B", 3)]` | `[("A", 1)]` (ordem crescente) | ❌ Falhou | #4 |
| CT10 | relatorios | Unitário / caixa-branca | Taxa de ocupação sem livros | Acervo vazio | `0.0` | `ZeroDivisionError` | ❌ Falhou | — |
| CT11 | livros | Unitário / caixa-preta | Busca sem diferenciar maiúsculas | Livro "Dom Casmurro"; busca por `"dom"` | 1 livro encontrado | 0 livros encontrados | ❌ Falhou | — |
| CT12 | storage | Integração | Salvar grava o arquivo dentro de `dados/` | `salvar()` executado no Linux | Arquivo `dados/biblioteca.json` | Arquivo criado com o nome `dados\biblioteca.json` na pasta atual (caminho só do Windows) | ❌ Falhou | #5 |
| CT13 | livros / relatorios | Integração | Remover livro com empréstimo ativo | Emprestar livro → `remover_livro` → `imprimir_resumo()` | Remoção bloqueada com erro claro | Remoção aceita; o resumo quebra com `TypeError` | ❌ Falhou | — |
| CT14 | livros | Unitário / partição de equivalência | Cadastro de livro com dados inválidos | `cadastrar_livro("", "", 2000, -2)` | `ValueError` | Livro aceito com `copias = -2` | ❌ Falhou | — |
| CT15 | API | Caixa-preta (Postman) | Fluxo pela API | `POST /api/livros` → `POST /api/usuarios` → `POST /api/emprestimos` → `GET /api/resumo` | Status 201/200 e resumo com 1 empréstimo ativo | A preencher após rodar no Postman | — | — |

> Os defeitos sem número de issue foram encontrados e documentados neste plano, mas ainda não foram registrados no GitHub.

## 7. Defeitos encontrados (resumo para as issues)

**Registrados como issue no GitHub**

| Issue | Título | Caso de teste | Gravidade | Tipo de manutenção |
|---|---|---|---|---|
| #1 | O limite de 3 empréstimos deixa fazer 4 (usa `>` em vez de `>=`) | CT03 | Alta | Corretiva |
| #4 | "Mais emprestados" vem na ordem crescente | CT09 | Média | Corretiva |
| #5 | Caminho do arquivo de dados só funciona no Windows | CT12 | Alta | Adaptativa |
| #6 | Refatorar `imprimir_resumo` e documentar os módulos | — (todos os testes devem continuar passando) | Baixa | Preventiva |
| #7 | Adicionar busca de livros por autor | Novo teste no PR | — | Evolutiva |

**Encontrados nos testes, ainda sem issue**

| Defeito | Caso de teste | Gravidade | Tipo de manutenção |
|---|---|---|---|
| Empréstimo sem cópia disponível deixa o estoque negativo | CT04 | Alta | Corretiva |
| Devolução não devolve a cópia ao estoque | CT05 | Alta | Corretiva |
| Multa cobra 1 dia a mais | CT06 | Média | Corretiva |
| Taxa de ocupação dá divisão por zero com acervo vazio | CT10 | Média | Corretiva |
| Busca por título diferencia maiúsculas e minúsculas | CT11 | Baixa | Corretiva |
| Remover livro emprestado quebra o relatório | CT13 | Alta | Corretiva |
| Cadastro de livro aceita título vazio e cópias negativas | CT14 | Média | Corretiva |
| `datetime.utcnow()` obsoleto no Python 3.12 | — | Baixa | Adaptativa |

## 8. Métricas (antes e depois)

| Métrica | Antes | Depois |
|---|---|---|
| Testes automatizados | 0 | |
| Testes passando | 0 | |
| Cobertura de código (%) | 0% | |
| Bugs abertos (issues de defeito: #1, #4, #5) | 3 | |
| Pull requests aceitos | 0 | |

**Medição inicial** (`pytest --cov=.` no commit `88165ed`): `collected 0 items`, `no tests ran`.

| Arquivo | Linhas (Stmts) | Não cobertas (Miss) | Cobertura |
|---|---|---|---|
| emprestimos.py | 40 | 40 | 0% |
| livros.py | 24 | 24 | 0% |
| main.py | 66 | 66 | 0% |
| relatorios.py | 58 | 58 | 0% |
| storage.py | 39 | 39 | 0% |
| usuarios.py | 17 | 17 | 0% |
| web.py | 170 | 170 | 0% |
| **TOTAL** | **414** | **414** | **0%** |

A coluna "Depois" é preenchida no fim do projeto, com o `pytest --cov` rodando na `main` depois de todos os PRs.

## 9. Rastreabilidade

Cada correção segue o fluxo **issue → branch → pull request → teste de regressão**:

1. A issue descreve o defeito e aponta o caso de teste (ex.: CT03).
2. A branch leva o número da issue (ex.: `fix/issue-1-limite-emprestimos`).
3. O PR cita a issue no texto (`Closes #1`) e só entra na `main` com o CI verde.
4. O teste automatizado do caso deixa de ser `xfail` e passa a ser teste de regressão.
