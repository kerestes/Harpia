# System One: apoio à decisão, dentro de limites claros

Um ponto que o Harpia leva a sério desde o desenho: responsabilidade de agente
e identidade de modelo são coisas diferentes. Um projeto pode usar um modelo
para implementar, outro para arquitetar, outros ainda para revisar — e a
configuração preferida para revisão é justamente usar famílias diferentes
quando o ambiente permite, para não repetir os mesmos pontos cegos.

```text
Tarefa aprovada
      |
      v
Modelo que implementa
      |
      v
Mudanças verificadas
      |
      +-------------------+
      v                   v
Modelo revisor A      Modelo revisor B
      \                   /
       +-----------------+
               v
   Evidência consolidada
```

O System One é o lado enxuto e estruturado desse desenho híbrido. Em vez de
pedir a um modelo grande que faça a engenharia inteira, ele responde perguntas
pequenas e bem formadas. Hoje (e em evolução) ele apoia:

- descoberta de tecnologias a partir do catálogo;
- classificação de projeto e de contexto;
- recomendação de gates opcionais;
- revisão da revisão — a análise de findings;
- sinalizar evidência faltando ou escopo querendo crescer sem ninguém
  perceber.

O trabalho pesado, que pede raciocínio contextual profundo — arquitetura,
implementação, desenho de testes, revisão independente e consolidação das
evidências — continua com os agentes System Two.

## Como o System One roda hoje

Uma instalação nova começa com `decider.provider: undecided`. Esse é um estado
seguro de espera: endpoint, modelo e referência de autenticação são nulos,
nenhum cliente é criado e nenhuma credencial é consultada. Configure o provedor
depois com `harpia systemone set`.

Três jeitos de rodar, todos explícitos na sua configuração:

- **Ollaya**, o serviço compatível configurado (local ou remoto, conforme o
  endpoint);
- **Jev/TypeSafe**, autenticado, com endpoint fixo;
- **nenhum** (`decider.provider: none`) — nesse modo, nenhum cliente HTTP é
  criado, nenhuma credencial é consultada, e o resto do MCP continua
  funcionando normalmente.

O Harpia não troca de provedor por conta própria nem faz fallback de um para
outro. As credenciais do Jev moram num único lugar: o arquivo local protegido
em `<platformdirs user data path>/harpia/secrets/jev`, fora do root gerenciado
descartável, com diretório em modo `0700` e arquivo em `0600`. Caminho inseguro,
simlink, arquivo não regular ou dono errado? Falha fechada, sem tentar outro
caminho. O arquivo é lido uma vez por processo MCP, na primeira decisão que
precisa de Jev, e relido quando o processo reinicia. Sem keyring, sem variável
de ambiente como plano B, sem CLI de gestão de segredos.

### Tentativas, esperas e timeouts

Cada cliente de provedor tenta no máximo três vezes. Ele só repete falha de
conexão/pré-transmissão e respostas HTTP 408, 429 e 5xx — timeout de leitura,
erro de autenticação, resposta malformada e companhia são terminais, sem
retentativa. Um `Retry-After` válido é respeitado até o teto de cinco segundos
por espera; sem ele, o recuo é de 0,5s e depois 1s. Como retentar pode custar
tempo e dinheiro, os diagnósticos continuam higienizados: credencial e corpo de
resposta nunca vazam.

Nos padrões: Ollaya usa o timeout de requisição configurado (120s no template
gerado); Jev recém-gerado usa 30s de requisição e 5s de conexão.

### Dois detalhes que vale conhecer

A descoberta de modelos do Jev pode devolver um alias, enquanto a resposta
reporta o modelo efetivamente usado. Isso é comportamento conhecido e
preservado. E a política de confiança da revisão de findings é neutra em
relação ao provedor: a calibração observada em Jev e em Ollaya não é presumida
equivalente.

Para fechar, o limite que nunca muda: o System One pode recomendar e
classificar — nunca descartar findings calado, autorizar implementação, aprovar
mudança de arquitetura ou promover tarefa.

Durante `harpia init` ou `harpia dev setup` interativos, o estado `undecided`
pergunta se o System One deve ser configurado. Recusar escolhe explicitamente
`none` e mostra a orientação `harpia systemone set`; isso não é um fallback
implícito de provedor. Os modelos do projeto são coletados separadamente, e as
preferências globais servem apenas como sugestão ou fallback para materializar
os revisores.
