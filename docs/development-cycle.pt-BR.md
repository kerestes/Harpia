# O ciclo de desenvolvimento

O Harpia tem dois fluxos de agentes bem diferentes — o bootstrap de um projeto
e o desenvolvimento do dia a dia — e um ciclo canônico único, centrado na
tarefa. Aqui você encontra os dois fluxos, os comandos de nível architect que
colocam o ciclo para girar e os comandos de desenvolvimento usados no próprio
repositório.

## Os dois fluxos de agentes

### Bootstrap de projeto

`planner` e `adopter` só aparecem na inicialização. Não são parte do caminho
normal de desenvolvimento.

Se o repositório está vazio:

```text
Repositório vazio
      |
      v
Planner
      |
      v
Contexto inicial e plano do projeto
```

Se já tem código dentro:

```text
Repositório com código
      |
      v
Adopter
      |
      v
Mapeamento do repositório e contexto inicial
```

Resumindo: o `planner` entende e planeja um projeto do zero; o `adopter`
inspeciona um codebase existente e monta o contexto Harpia ao redor dele. Os
dois são chamados na inicialização, quando cabe — não são o caminho de
implementação do dia a dia.

### Desenvolvimento normal

O ciclo do dia a dia começa sempre do mesmo lugar: você, o architect e uma
tarefa aprovada.

```text
Operador humano
      |
      v
Architect e tarefa aprovada
      |
      v
Agente de implementação — testes primeiro
      |
      v
Verificação centralizada
      |
      +------------------+------------------+
      v                  v                  v
  Revisor 1        Revisor 2       Gates especialistas escolhidos
      \                  |                  /
       +-----------------+-----------------+
                         v
          Relatório consolidado de desvios
                         |
                         v
        Análise dos findings via MCP do Harpia
                         |
                         v
                 Sua disposição
                   /            \
                  v              v
            Correção        Revisor de contexto
                                     |
                                     v
                              Promoção final
```

Alguns cuidados embutidos nesse desenho: os revisores independentes fazem a
primeira avaliação sem ler o relatório um do outro; os gates especialistas são
escolhidos pelo escopo da tarefa e pela sua autorização; e, depois da
consolidação, o architect roda a análise consultiva via `harpia_review_findings`
**antes** de pedir a sua disposição. Consultiva mesmo: resultado pendente,
incerto ou indisponível fica visível como resultado — ele não corrige finding,
não muda severidade nem promove tarefa por conta própria. E o par de revisores
obrigatório fica fora da seleção de gates opcionais, sempre. A revisão final de
contexto também roda a auditoria de saúde do contexto: alertas de tamanho contra
as linhas advisory do índice, ciclo de vida das decisões, condições de criação e
drift de crescimento; divisões, aposentamentos e consolidações justificados são
aplicados no mesmo passe, e a auditoria nunca reescreve o contexto
automaticamente.

## O ciclo canônico, em uma figura

```mermaid
flowchart TD
    O[Operador humano] --> A[Architect]
    A --> T[Tarefa ativa aprovada]
    T --> D[Agente de implementação: testes e código]
    D --> V[Architect: verificação]
    V --> R1[Revisor independente 1]
    V --> R2[Revisor independente 2]
    V --> G[Gates especialistas autorizados]
    R1 --> F[Findings consolidados]
    R2 --> F
    G --> F
    F --> A2[MCP do Harpia: análise de findings]
    A2 --> H{Sua disposição}
    H -->|Trabalho corretivo| D
    H -->|Prosseguir| C[Revisor de contexto]
    C --> P[Validação do architect]
    P --> E[Promoção autorizada]
```

A tarefa ativa é o contrato que todo mundo compartilha. Nela ficam registrados:
objetivo, escopo e o que está fora; arquivos permitidos; critérios de aceite;
comandos de verificação e as evidências; quem revisa o quê; a linhagem das
tarefas corretivas; suas decisões e os bypasses autorizados; e, no fim, a
evidência de conclusão e o status.

Detalhe que importa: a evidência de verificação precisa corresponder ao estado
do repositório que está sendo revisado. Mudou código depois da verificação?
Precisa verificar de novo antes da próxima revisão.

## Comandos do architect

Atenção: isto aqui não é comando de terminal. São instruções que você dá ao
agent architect.

### Colocar o ciclo para girar

```text
Proceed with the canonical cycle.
```

Só use depois que plano e escopo estiverem aprovados. A partir daí, o architect
cria ou ativa a tarefa, delega a implementação para o papel nomeado nela, roda
a verificação declarada, lança a revisão independente, consolida os findings,
roda a análise consultiva e para na sua disposição — sem aprovar nada sozinho.

### Conferir se restou alguma pergunta em aberto

```text
Are there any open questions remaining?
```

É a última checagem antes de implementar, e quem faz é o architect: relê plano,
decisões, contexto, repositório e testes relevantes e só reporta o que de fato
continua em aberto e pode mexer na implementação.

O que essa instrução **não** faz:

- não autoriza implementar;
- não delega agentes;
- não lança revisões;
- não cria nem mexe na tarefa ativa;
- não promove tarefa nenhuma.

E vale o lembrete: um "continue" genérico não substitui a autorização explícita
para iniciar o ciclo canônico.

## Comandos de desenvolvimento

O Harpia mira Python 3.11–3.15 e usa `uv`:

```bash
uv sync --group dev
uv run harpia --version
```

As verificações do projeto:

```bash
uv run pytest
uv run ruff check .
uv run mypy
uv build --wheel
```

E para ver tudo o que a CLI oferece agora:

```bash
uv run harpia --help
```

Sobre contribuir — instalar, preparar a cópia e abrir PR apontando para uma
tarefa promovida — o passo a passo está no [guia de contribuição](../CONTRIBUTING.pt-BR.md).
