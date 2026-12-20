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
  -> seleciona um harness registrado e trata System One e modelos locais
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
- seleciona apenas um harness registrado; harnesses detectados ou compatíveis
  mas não registrados são apenas informativos, e a ausência de harness
  registrado interrompe o fluxo antes de qualquer gravação;
- se o System One estiver `undecided`, pergunta se ele deve ser configurado
  agora; recusar aplica explicitamente o estado `none` e mostra a orientação
  `harpia systemone set`;
- o fluxo interativo sempre coleta modelos locais do projeto; as preferências
  globais servem apenas como sugestão ou fallback;
- cria `.harpia/project.yml` e o esqueleto de contexto/tarefas;
- materializa planner ou adopter conforme o modo, context-reviewer e o par de
  revisores no harness configurado, não o perfil canônico completo, e
  persiste o harness selecionado no projeto;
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
  -> seleciona um harness registrado
  -> trata System One adiado e modelos locais do projeto
  -> normaliza os metadados locais
  -> planeja o perfil curado de contribuidor
  -> materializa agentes e skills registrados
  -> tenta registrar no índice central (best-effort)
```

Um detalhe importante: se o registro no índice central falhar, **nada é
desfeito** — os arquivos locais ficam como estão. O writer limitado só faz
rollback das próprias falhas de escrita/materialização.

No checkout do Harpia, `harpia dev setup --check` pré-visualiza sem gravar no
checkout ou no índice; `--check --json` apresenta JSON. `--json` exige
`--check`. A inicialização da CLI ainda pode criar a raiz gerenciada e gravar
um log. `--repair` repara explicitamente metadados inválidos elegíveis somente
quando a identidade é válida por si só e a versão inteira do schema não é mais
nova; cria um `project.yml.bak` com os bytes originais sem sobrescrever outro.
Caminhos inseguros, identidade inválida, versões mais novas ou sem ordem e
conflitos no grafo são recusados. Possíveis órfãos antigos são informados, não
apagados. `--refresh` pré-autoriza a substituição dos alvos gerados alterados
informados; sem essa opção, a substituição exige confirmação. Pré-visualize
esses modos com `--check` antes de aplicá-los. A comparação de snapshots não é
um compare-and-swap atômico, e rollback não é recuperação durável de falhas.

## Modelos e diagnósticos

`harpia models show` mostra as atribuições atuais dos revisores e as
configurações do System One apenas para leitura; `--global` ou `--local`
também mostra o respectivo escopo bruto, e `--json` apresenta JSON. Declarações
do projeto para o harness configurado prevalecem sobre as preferências da
instalação; um único modelo é compartilhado pelos dois revisores. Para
pré-visualizar mudanças, use `harpia models set --global --dry-run
provider/model` ou `harpia models clear --local --dry-run`. Set aceita um ou
dois identificadores; set e clear exigem exatamente um entre `--global` e
`--local`. Sem `--dry-run`, gravam nesse escopo, mas não rematerializam agentes.
As configurações do System One são apenas exibidas aqui. Identificadores em
forma de URL podem ser ocultados de modo indistinguível; não inclua credenciais.

`harpia status --directory . --json` informa evidências da instalação, projeto,
índice e revisores; `harpia doctor --directory . --json` também verifica saúde
e reconciliação sem aplicá-la. Algumas verificações podem estar indisponíveis.
Status retorna 0 para findings informados; doctor retorna 1 para erros. Ambos
podem falhar, e a inicialização da CLI pode gravar um log gerenciado.
Identificadores em forma de URL não HTTP podem expor credenciais nos
diagnósticos; não inclua credenciais neles.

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
