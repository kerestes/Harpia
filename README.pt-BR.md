<p align="center">
  <img src="./logo_harpia.jpeg" alt="Logotipo do Harpia" width="720">
</p>

<p align="center">
  🇬🇧 <a href="README.md">English</a> ·
  🇧🇷 <a href="README.pt-BR.md"><strong>Português</strong></a> ·
  🇫🇷 <a href="README.fr.md">Français</a>
</p>

# Harpia

### Hybrid Agent Routing & Pruned Index Architecture

**Um framework de engenharia de software assistida por IA que conhece o contexto do projeto.**

Em vez de tratar agentes, skills e fluxo de trabalho como três coisas separadas — só uma biblioteca de prompts, só um acervo de skills ou só um executor de tarefas —, o Harpia junta essas peças num sistema só: ele entende o contexto do projeto, escolhe quais agentes e skills fazem sentido para cada tarefa e monta um plano claro, respeitando o escopo aprovado e as verificações exigidas.

Na prática, o resultado é um ambiente de desenvolvimento em que cada parte tem seu papel: os agentes investigam, implementam, testam, revisam e cuidam do contexto; as skills entregam o conhecimento técnico específico; os pipelines coordenam quem faz o quê, e quando; e a pessoa operadora continua no controle das autorizações, das exceções, das decisões de arquitetura e da promoção final. O MCP faz essa ponte com os harnesses e ferramentas compatíveis, e o contexto estruturado em `.harpia` guarda o que vale como verdade, por que cada decisão foi tomada e qual evidência sustenta cada mudança.

Por cima disso, o Harpia tem uma camada enxuta de apoio à decisão, o **System One**: ela ajuda a classificar o contexto, a avaliar propostas de tecnologia a partir do catálogo e a sugerir gates opcionais, enquanto agentes System Two — mais capazes — cuidam de projeto, implementação, testes e revisão. O System One opina, ajuda a decidir; quem autoriza é sempre gente. Ele não aprova nada por conta própria.

> **A IA propõe. A evidência orienta. Quem autoriza é gente.**

## Índice

- [Premissas](#premissas)
- [O que o Harpia já faz](#o-que-o-harpia-já-faz)
- [Primeiros passos](#primeiros-passos)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Como contribuir](#como-contribuir)
- [Documentação complementar](#documentação-complementar)
- [Licença](#licença)

## Premissas

O Harpia se apoia em poucas premissas simples de engenharia. Elas servem para reduzir o risco, não para garantir que tudo saia certo.

### Testes primeiro protegem a intenção

Sessões longas com IA tendem a ir se afastando dos requisitos originais. Escrever os testes antes de implementar transforma o comportamento combinado numa especificação executável — e ela continua lá, mesmo quando o contexto inicial do modelo já mudou.

Para qualquer mudança de comportamento, o Harpia trata esse ciclo teste-primeiro como parte do próprio processo de engenharia:

```text
Contexto enxuto e relevante
      |
      v
Entendimento dos requisitos
      |
      v
Especificação executável — RED
      |
      v
Implementação — GREEN
      |
      v
Refatoração e verificação
```

### Revisores diferentes enxergam o que o autor não vê

Quem revisa o próprio código tende a repetir as mesmas premissas que levaram ao erro original. Revisores independentes, trabalhando com modelos diferentes, costumam enxergar interpretações, detalhes que passaram e até alucinações que uma revisão homogênea deixaria escapar.

Por isso o Harpia prefere separar quem implementa de quem revisa — idealmente com modelos de famílias ou provedores diferentes. Isso não cria independência estatística nem garante software correto; só aumenta bastante a chance de um erro passar por mais de um par de olhos.

### A IA decide dentro de limites — quem define os limites é o processo

Requisições tipadas, validação do catálogo, contratos de tarefa bem definidos, fronteiras claras de permissão, escritas controladas, testes e evidência registrada: é esse conjunto que delimita onde o modelo pode agir por conta própria. Os agentes probabilísticos trabalham dentro dessas fronteiras — elas, e não o modelo, são a arquitetura da aplicação.

## O que o Harpia já faz

O Harpia ainda é um MVP em estágio inicial, mas já entrega bastante coisa:

- inicialização de projetos, com identidade local de instância e registro best-effort no índice central de coordenação;
- um fluxo próprio de preparação para quem vai contribuir com o próprio repositório;
- contexto de projeto estruturado e registros de governança de tarefas;
- materialização canônica de planner, adopter, context-reviewer e do par de revisores independentes;
- um registro com 86 skills portáteis, independentes de harness;
- composição hierárquica de skills, totalmente tipada;
- materialização para OpenCode, Codex e Claude Code;
- descoberta declarativa de tecnologias a partir do catálogo;
- apoio à decisão com Ollaya ou Jev — ou nenhum decider, se você preferir;
- um servidor MCP com ferramentas de status, catálogo, stack, ciclo de vida das tarefas, gates, findings, skills, modelos dos revisores e worktrees;
- um ciclo completo de instalação, atualização e remoção no Linux, com staging e recuperação.

Vale notar: a interoperabilidade real com as CLIs do Codex e do Claude Code depende de esses executáveis estarem instalados no ambiente, e a aplicação nativa de permissões é best-effort onde o harness não oferece controles equivalentes.

As instruções dos agentes e os contratos de governança descrevem o ciclo canônico de engenharia, que o architect conduz de ponta a ponta — mantendo autorização, disposição e promoção como decisões suas, checkpoints humanos explícitos e intencionais.

## Primeiros passos

### Instalar no Linux

Sem um checkout, instale a versão estável mais recente com o bootstrap fixado:

```bash
curl -fsSL https://raw.githubusercontent.com/kerestes/Harpia/v0.1.2/remote-install.sh | bash
```

O bootstrap vincula os metadados e os dois arquivos à mesma release do GitHub,
verifica `SHA256SUMS` e executa o instalador existente em um diretório
temporário. Esse método depende da rede e a origem do curl não é autenticada de
forma independente; o modo sem terminal é limitado e etapas interativas falham
claramente.

A partir de um checkout do Harpia, comece visualizando o que seria feito:

```bash
./install.sh --dry-run
```

Depois, aplique a instalação de verdade:

```bash
./install.sh --apply
```

O instalador suporta Python 3.11–3.15. Uma instalação nova deixa o System One indeciso ("undecided"); configure-o depois com `harpia systemone set`. As configurações válidas existentes do System One e as preferências de modelo são preservadas na reinstalação. Ele não mexe nos arquivos de inicialização do seu shell, não instala drivers de GPU e não remove o Ollaya, seus modelos ou arquivos de projeto. O ciclo completo está em [Instalação, atualização e remoção](docs/installation.pt-BR.md).

### Atualizar a partir de um checkout do Harpia

Estando no próprio repositório, dá para atualizar só o runtime Python gerenciado:

```bash
cd /path/to/Harpia
harpia update
```

Após uma atualização bem-sucedida, execute `harpia dev setup` manualmente no
checkout do Harpia se precisar atualizar os recursos de contribuição; o update
não executa esse passo.

O comando confere o checkout canônico e o interpretador gerenciado, monta e testa um ambiente virtual candidato num diretório neutro e só então o promove, tentando recuperar em caso de falha. Os detalhes estão em [Instalação, atualização e remoção](docs/installation.pt-BR.md).

### Criar um projeto novo

```bash
cd /path/to/your/project
harpia init
```

A inicialização seleciona um harness registrado e coleta as informações do
projeto, os modelos locais e as preferências de política do repositório. Se o
System One estiver `undecided`, ela oferece configuração imediata ou o estado
explícito `none`, com a orientação `harpia systemone set` para depois. Nada é
escrito sem a sua confirmação da política. Veja [Preparação de projetos](docs/project-setup.pt-BR.md).

### Preparar sua cópia para contribuir com o Harpia

Estando no próprio repositório:

```bash
harpia dev setup
```

Para pré-visualizar, use `harpia dev setup --check` (adicione `--json` para
JSON). A inicialização da CLI ainda pode gravar um log gerenciado. O guia de
preparação explica o reparo e a atualização explícitos.

Consulte as atribuições dos revisores com `harpia models show`, o estado da
instalação e do projeto com `harpia status` e a saúde com `harpia doctor`.
São comandos da CLI; `harpia_status` é uma ferramenta MCP distinta.

Não confunda com o `harpia init`: este comando prepara o checkout do Harpia como projeto de contribuidor e instala o perfil curado de agentes para o harness que você configurou. Detalhes em [Preparação de projetos](docs/project-setup.pt-BR.md) e no [guia de contribuição](CONTRIBUTING.pt-BR.md).
Não confunda com o `harpia init`: este comando prepara o checkout do Harpia
como projeto de contribuidor e instala o perfil curado de agentes para um
harness registrado e selecionado. Detalhes em [Preparação de projetos](docs/project-setup.pt-BR.md) e no [guia de contribuição](CONTRIBUTING.pt-BR.md).

## Estrutura do repositório

| Caminho | Para que serve |
|---|---|
| `src/harpia/` | A aplicação Python e seus adaptadores |
| `catalog/stacks/` | Recursos declarativos para descoberta de tecnologias |
| `libraries/agents/` | Agentes canônicos, independentes de harness |
| `libraries/skills/` | Skills portáteis canônicas e seu registro |
| `templates/` | Templates de projeto, de configuração global e de stacks |
| `docs/` | Documentação aprofundada e relatórios de teste |
| `.harpia/` | O contexto e a governança do próprio Harpia |
| `tests/` | Testes unitários, de integração, de empacotamento e de ciclo de vida isolado |

O `.harpia/` guarda o contexto de desenvolvimento do próprio Harpia. Já os recursos distribuíveis — agentes e skills — ficam em `libraries/`.

## Como contribuir

Contribuir com o Harpia segue o protocolo de tarefas do próprio Harpia: instale, rode `harpia dev setup` na sua cópia, conduza o ciclo canônico completo e abra um pull request referenciando sua tarefa promovida, o bundle de findings e as atualizações de contexto. O passo a passo completo está no [guia de contribuição](CONTRIBUTING.pt-BR.md); as regras do repositório estão no [AGENTS.md](AGENTS.md).

## Documentação complementar

Aprofundando:

- [Instalação, atualização e remoção](docs/installation.pt-BR.md)
- [Preparação de projetos](docs/project-setup.pt-BR.md)
- [Arquitetura](docs/architecture.pt-BR.md)
- [O ciclo de desenvolvimento](docs/development-cycle.pt-BR.md)
- [Interface MCP](docs/mcp-interface.pt-BR.md)
- [System One: apoio à decisão](docs/system-one.pt-BR.md)
- [Contexto e governança de tarefas](docs/governance.pt-BR.md)

Relatórios de teste:

- [Relatório de seleção de gates do Ollaya](docs/reports/ollaya-gate-selection.md)
- [Relatório de triagem de alertas do System One](docs/reports/system-one-alert-triage.md)
- [Relatório de revisão de findings do System One](docs/reports/system-one-finding-review.md)
- [Benchmark de busca no histórico do System One](docs/reports/system-one-history-query-benchmark.md)

Referência:

- [Catálogo de tecnologias](catalog/stacks/README.md)
- [Biblioteca de agentes e skills](libraries/skills/README.md)
- [Índice do contexto do projeto](.harpia/context/index.md)
- [Mapa de módulos](.harpia/context/modules.md)
- [Guia de contribuição](CONTRIBUTING.pt-BR.md)
- [Instruções para contribuidores e agentes](AGENTS.md)

## Licença

O Harpia é distribuído sob a [Licença MIT](LICENSE).

---

**A inteligência pode ser probabilística. O processo de engenharia, não: ele precisa ser responsável.**
