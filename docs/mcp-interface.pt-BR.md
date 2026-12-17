# Interface MCP

O Harpia roda como um servidor MCP local, falando `stdio` com o harness. Por
dentro, é simples: o adaptador MCP traduz cada chamada para as mesmas
requisições tipadas que a CLI usa, despacha para a engine e devolve o resultado
já formatado. Na instalação, o servidor é registrado globalmente no harness que
você escolheu (OpenCode, Codex ou Claude Code) — você não precisa iniciar nada
na mão; o `harpia-mcp` roda manualmente apenas para depuração.

| Ferramenta | Para que serve | Escreve em disco? |
|---|---|---|
| `harpia_status` | Versão instalada e status do serviço | Não |
| `decide_stack` | Sugere tecnologias a partir de uma descrição do projeto, com base no catálogo. Independente de projeto: sem `directory`, sem registro | Não |
| `list_stack_catalog` | Lista as quatro categorias do catálogo (id/label canônicos) | Não |
| `check_stack_compatibility` | Confere uma tecnologia específica no catálogo declarativo | Não |
| `implement_stack` | Materializa agentes e skills a partir de um plano explícito e aprovado | Sim, escritas limitadas no projeto |
| `sign_task` | Cria o cabeçalho assinado da tarefa atual da instância exata; com consentimento de overwrite, arquiva o predecessor antes | Sim, escritas limitadas no projeto |
| `select_gates` | Classifica quais gates opcionais disponíveis a tarefa pede, usando o cabeçalho atual e o apoio à decisão configurado | Não |
| `harpia_review_findings` | Analisa findings (modo consultivo) ou grava o lote completo de revisão de um participante declarado (modo participante) | Consultivo: não. Participante: sim, escritas limitadas |
| `resume_findings` | Retorna os resumos (front matter) dos relatórios de participantes que realmente enviaram | Não |
| `promote_task` | Arquiva a tarefa atual assinada e o bundle de findings em `past/` | Sim, escritas limitadas no projeto |
| `search_past_tasks` | Busca por palavras-chave nos arquivos de tarefas passadas da instância (só versão 2 estrita) | Não |
| `resolve_reviewer_models` | Resolve, ao vivo, quais modelos o par de revisores deve usar — com fonte por slot e divulgação de drift | Não |
| `create_worktree` | Cria um worktree Git genérico, com preparação Harpia opcional | Efeitos no Git; escritas limitadas quando preparado |
| `search_skills` | Busca em descrições de skills contextuais e retorna metadados | Não |
| `load_skill` | Carrega metadados e o corpo completo de uma skill contextual | Não |
| `list_skills` | Lista metadados de skills sem corpos, independentemente do projeto | Não |
| `bind_skills` | Vincula skills explícitas à instância local e as materializa | Escritas limitadas no projeto |

As fronteiras que mais importam:

- **`decide_stack` propõe, não aprova.** Ele não valida compatibilidade completa
  da stack nem gera código de aplicação.
- **`check_stack_compatibility` olha uma tecnologia por vez.** Combinações
  inteiras de stack estão fora do escopo dele.
- **`implement_stack` só aplica plano aprovado.** Materializar agentes e
  skills, sim; fazer scaffolding da sua aplicação, não.
- **`sign_task` só cria o cabeçalho.** Nunca recebe o corpo da tarefa e não
  autoriza implementação nenhuma. Com overwrite consentido, o predecessor
  escrito é arquivado verbatim antes de ser substituído.
- **`select_gates` nunca chuta tudo ou nada.** Sem apoio à decisão disponível,
  o resultado é pendente/manual — para você decidir, não para a ferramenta
  decidir por você.
- **`harpia_review_findings` tem dois modos.** O consultivo não escreve nada.
  O de participante é a fronteira controlada de submissão: grava exatamente um
  relatório por participante declarado, em
  `.harpia/tasks/findings/<task_id>/`. Nenhum dos dois corrige findings, muda
  severidade ou substitui a disposição do architect/operador.
- **`resume_findings` só fala de quem realmente enviou.** Relatório presente é a
  evidência; participante ausente simplesmente não aparece.
- **`promote_task` não decide nada.** Ele só arquiva a finalização declarada
  por quem chamou (`promoted` ou `deprecated`) e não valida participante algum.
- **`search_past_tasks` fica dentro da instância.** Palavras-chave são
  obrigatórias e a avaliação cobre uma janela limitada de candidatos.
- **`resolve_reviewer_models` só lê.** Não escreve nada nem lança revisor; os
  campos `model:` materializados são evidência gerada, e divergências são
  divulgadas, não escondidas.
- **Skills não são permissão.** Buscar e carregar uma skill é uma operação de
  consulta a recursos — não concede direito de execução de coisa alguma.
- `list_skills` descobre metadados sem corpos; `bind_skills` vincula IDs
  explícitos não identitários a um agente após confirmação, preservando a
  composição da stack. Uma repetição idêntica é permitida, mas uma configuração
  divergente ou um `implement_stack` posterior é recusado. Após o vínculo,
  reinicie o harness e selecione `architect`; arquivos gerados modificados ou
  inseguros são recusados.

## Findings: o que são e o que a revisão de revisões faz com eles

Um **finding** é uma observação nascida na revisão: pode ser um bug de fato,
um desvio de um critério de aceite, uma violação de escopo, uma lacuna de
teste ou de evidência, ou um possível problema estrutural, de segurança ou de
arquitetura. Só porque um revisor apontou, não vira verdade automática.

O `harpia_review_findings` recebe esses apontamentos e os cruza com a tarefa
atual e o contexto do projeto. Ele ajuda a responder perguntas como: a
evidência sustenta a alegação? A alegação está dentro ou fora do escopo? O
comportamento descrito é alcançável nos contratos atuais? A solução proposta é
proporcional? A alegação bate nos critérios de aceite?

O retorno vem em sinais estruturados — por exemplo `alert_detected`,
`human_review_required` ou `no_suspicion_detected` — preservando os findings
originais intactos. É um System One revisando a revisão: útil para chamar
atenção, incapaz de decidir verdade, severidade, correção, aceitação de risco
residual ou promoção. Resultado incerto ou conflitante continua visível, para
disposição sua ou do architect.

## As ferramentas do catálogo de stacks

As quatro ferramentas de stack trabalham sobre os mesmos IDs canônicos do
catálogo validado — e foram desenhadas para não se confundirem:

- `list_stack_catalog` apenas descobre: sem argumentos, lista somente
  `language`, `framework`, `storage` e `frontend_technology` como pares
  `id`/`label`. Eixos opcionais são representados por ausência, sem sentinelas.
- `check_stack_compatibility` confere **uma** tecnologia, numa **única**
  categoria. Aceita IDs canônicos e aliases conhecidos e responde nomes não
  suportados com a lista determinística `available_ids`. Versões e
  combinações completas: fora de escopo.
- `decide_stack` propõe e aponta o que falta: usa o catálogo sobre uma
  descrição de projeto. É independente de projeto — sem `directory`, sem
  instância, sem registro. Não aprova stack e não escreve arquivo.
- `implement_stack` aplica: consome IDs canônicos explícitos e aprovados para
  materializar agentes e skills pelo writer limitado. Não gera código de
  aplicação nem aprova compatibilidade. Recebe `directory` absoluto,
  `technology_ids` não vazio e `component_agent_ids` explícito, ambos
  confirmados pelo usuário. Dependências de linguagem declaradas são validadas,
  não escolhidas automaticamente; skills selecionadas sem destinatário
  elegível fazem a operação falhar antes das escritas.

Em resumo: descoberta, decisão e aplicação são três fronteiras separadas. Um
ID do catálogo pode viajar de uma ferramenta à outra — mas nenhuma delas chama
ou substitui outra silenciosamente.
