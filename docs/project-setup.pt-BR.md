# Preparação de projetos

Existem dois caminhos para deixar um repositório pronto para o Harpia:
`harpia init`, para projetos em geral, e `harpia dev setup`, para quem vai
trabalhar no próprio Harpia. Completando o quadro: `harpia reconcile` mantém o
índice central de coordenação alinhado às identidades locais, e worktrees Git
podem nascer já como instâncias derivadas.

## Criando um projeto: `harpia init`

Por baixo dos panos, é um fluxo tipado da CLI para a engine:

```text
harpia init
  -> valida o diretório atual e procura conflitos
  -> pergunta nome do repositório e modelos
  -> você escolhe a política do repositório
  -> confirmação explícita
  -> requisição tipada para a engine
  -> esqueleto de contexto e tarefas
  -> materializa planner ou adopter, context-reviewer e revisores
  -> grava arquivos pelo writer limitado
  -> tenta registrar no índice central (best-effort)
```

Na prática:

- tudo acontece no diretório onde você está;
- se houver conflito duro (por exemplo, um `.harpia` já existente), ele para
  **antes** de interagir ou escrever qualquer coisa;
- cria `.harpia/project.yml` e o esqueleto de contexto/tarefas;
- materializa os agentes canônicos no harness configurado;
- preserva arquivos nativos alheios que já estavam lá;
- pede confirmação antes de substituir qualquer alvo exato do Harpia;
- grava só pelo writer limitado, com validação de caminho e rollback;
- não gera código de aplicação nem tenta adivinhar a stack inteira.

Harnesses suportados: OpenCode, Codex e Claude Code.

## Preparando para contribuir: `harpia dev setup`

Este é o comando de quem vai mexer no próprio Harpia:

```text
harpia dev setup
  -> valida o checkout e o núcleo instalado
  -> carrega o harness global configurado
  -> normaliza os metadados locais
  -> planeja o perfil curado de contribuidor
  -> materializa agentes e skills registrados
  -> tenta registrar no índice central (best-effort)
```

Um detalhe importante: se o registro no índice central falhar, **nada é
desfeito** — os arquivos locais ficam como estão. O writer limitado só faz
rollback das próprias falhas de escrita/materialização.

O perfil de contribuidor dá ao trabalho de implementação um escopo restrito ao
repositório e ao architect autoridade tipada de inspeção e coordenação de Git.
Onde o harness não consegue aplicar uma regra de verdade, isso é dito
abertamente como limite best-effort — nunca vendido como garantia.

## Reconciliação: `harpia reconcile`

`harpia reconcile [DIRECTORY]` compara o grafo local de instâncias com o índice
central de coordenação. É só CLI (não há ferramenta MCP correspondente), aplica
por padrão — use `--check` para apenas ver — e só corrige o que é seguro
corrigir: locators que mudaram de lugar e arestas de derivação divergentes, e
só para instâncias apresentadas localmente. Ele nunca registra pendentes por
conta própria, nunca apaga entradas velhas e nunca reescreve entradas em
conflito.

## Worktrees Git

`harpia worktree` cria worktrees Git com preparação opcional do Harpia
(`--prepare none|recreate|copy`); quando preparado, o destino nasce como
instância derivada, com identidade própria. O mesmo recurso existe via MCP
como `create_worktree`.
