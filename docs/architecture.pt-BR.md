# Arquitetura

A ideia central do Harpia é simples: separar quem recebe o pedido, quem decide
e quem escreve em disco. Esta página mostra como o código se organiza e como
agentes e skills são escolhidos e combinados. Para o estado vivo da engenharia
deste repositório, o lugar certo é o [índice de contexto do projeto](../.harpia/context/index.md).

```text
Adaptador CLI ------\
                      -> requisição tipada -> caso de uso da engine
Adaptador MCP ------/                         |
                                    catálogo / decider
                                    agentes / skills
                                              |
                               plano aprovado -> writer limitado
```

As fronteiras principais:

| Fronteira | Responsabilidade |
|---|---|
| `adapters/cli` | Sintaxe, interação e apresentação no terminal |
| `adapters/mcp` | Schemas MCP, tradução de entradas e apresentação de resultados |
| `engine` | Requisições tipadas, despacho e os casos de uso da aplicação |
| `decider` | Apoio estruturado à decisão (Ollaya, Jev ou nenhum provedor) |
| `catalog` | Tecnologias e perguntas declarativas, em YAML versionado |
| `agents` | Registro de agentes, planejamento de papéis e materialização nativa |
| `skills` | Registro de skills, composição, carga e materialização |
| `permissions` | Resolução das capacidades e dos escopos efetivos |
| `scaffolding` | Aplicação controlada de arquivos do projeto, com rollback |
| `config` | Configuração de projeto/global, resolução da instância local e o índice central de coordenação |
| `install` | Onboarding Linux, staging, continuação, registro, update e remoção |

Duas regras valem para tudo: o decider propõe decisões e planos, mas nunca
escreve arquivo de projeto — quem escreve é o writer de scaffolding, sempre
dentro de um plano aprovado. E tudo é arquivo: configuração, contexto, tarefas
e catálogo. Nada de banco de dados, nada de sistema genérico de plugins
dinâmicos nesta fase.

## Como agentes e skills são escolhidos

Nada aqui é "jogar tudo no prompt". Quem entra em cada tarefa é o resultado de
uma resolução explícita:

```text
Papéis de agentes registrados
          +
Plano de catálogo aprovado
          +
Contexto da tarefa ou da invocação
          +
Exigências de verificação
          |
          v
Plano de skills resolvido
          |
          v
Plano de agentes resolvido
          |
          v
Materialização nativa (opcional)
```

Esse plano pode combinar:

- skills vinculadas ao papel de cada agente;
- skills exigidas pelo plano tecnológico aprovado;
- skills contextuais escolhidas para aquela tarefa;
- skills de verificação, no estágio final de revisão.

O registro confere metadados, regras de ativação, relacionamentos, conflitos,
dependências e caminhos de origem. O Harpia não sai adivinhando skills a
partir de texto solto, apelidos ou da saída de um modelo.

E um ponto que costuma confundir: escolher uma skill **não** concede
permissão de executar coisa alguma. Permissões são resolvidas à parte e
estreitadas por proteções sistêmicas, pela política do projeto, pelo escopo
da tarefa, do componente e da invocação, e pelo que o harness consegue
realmente aplicar.
