# Contexto e governança de tarefas

O Harpia separa, de propósito, duas coisas que costumam virar bagunça: o que é
verdade **agora** sobre o projeto, e o histórico do que já aconteceu. O
primeiro mora em `.harpia/context/`; o segundo, em `.harpia/tasks/`.

```text
.harpia/
├── context/
│   ├── index.md          <- o roteador: diz o que ler, e quando
│   ├── current_state.md  <- o estado atual, verificado
│   ├── architecture.md
│   ├── modules.md
│   ├── decisions.md
│   ├── objectives.md
│   └── observability.md
└── tasks/
    ├── current.md        <- a tarefa ativa (estado local, não vai para PR)
    ├── past/             <- tarefas promovidas e arquivadas
    │   └── findings/     <- bundles de findings por tarefa
    ├── backlog/
    └── future/
```

O índice de contexto é a porta de entrada: ele encaminha agentes e pessoas aos
fatos relevantes e mantidos, sem despejar tudo de uma vez. A tarefa ativa
define o escopo corrente e guarda a evidência do trabalho. Juntos, eles contam
a história completa: o contexto diz o que vale hoje; o histórico de tarefas
diz o que aconteceu, por que cada decisão foi tomada e quais exceções foram
autorizadas.

Uma consequência prática disso para você, contribuindo: só o que está em
`.harpia/tasks/past/` (tarefas arquivadas e seus bundles de findings) viaja no
pull request. A tarefa ativa e a identidade local da sua instância são estado
da sua máquina — ficam fora, como manda o [guia de contribuição](../CONTRIBUTING.pt-BR.md).

Quem mantém o contexto depois da implementação e da revisão é o
`context-reviewer`. A regra dele é simples: contexto se mantém, não se
acumula — nada de transformar os documentos num diário de atividades sem fim.
Cada refresh também roda uma auditoria de saúde do contexto: os tamanhos dos
documentos seguem linhas de alerta advisory registradas no índice de contexto,
não regras rígidas — cruzar uma linha aciona uma revisão semântica documentada,
nunca uma divisão automática, e um documento coerente acima da sua linha é
legítimo. A reorganização acontece por costura de domínio com justificativa
registrada (costura de domínio, padrão de acesso, checagem de absorção);
`decisions.md` guarda apenas decisões com impacto prospectivo, declarando
decisão, motivação e vigência; e os documentos de estado crescem por
necessidade, cada acréscimo substituindo texto obsoleto ou registrando um fato
genuinamente novo.
