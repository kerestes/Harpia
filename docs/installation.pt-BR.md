# Instalação, atualização e remoção

A instalação do Harpia no Linux é um processo em etapas, com um runtime
descartável e reconstruível a cada instalação. Esta página conta o ciclo
completo: instalar, atualizar o runtime a partir do repositório e remover.
Para os comandos rápidos, volte ao [README](../README.pt-BR.md).

## Como a instalação funciona

```text
install.sh
  -> validação de pré-requisitos
  -> onboarding do provedor (Ollaya, Jev ou nenhum decider)
  -> ambiente virtual de staging
  -> cópia limpa dos fontes
  -> build e instalação da wheel
  -> teste rápido de importação no runtime gerenciado
  -> continuação gerenciada
  -> finalização de configuração e launchers
  -> registro do MCP no harness
  -> verificação de saúde do harness escolhido
  -> promoção ou recuperação
```

Pense em duas fases. A primeira, leve, roda no seu Python e só valida o
ambiente enquanto prepara um root de staging descartável. A segunda roda com o
interpretador gerenciado e faz o trabalho que depende das dependências. Nada vira
"a instalação oficial" até wheel, instalação, importação, configuração e
registro passarem em todas as verificações.

O `./install.sh --dry-run` apenas valida e mostra o plano — sem rede e sem
mexer em nada. O `--apply` instala de verdade, e só com a sua autorização.

O onboarding do provedor é sempre uma escolha explícita sua: Ollaya, Jev ou
nenhum decider, cada um com autorização própria. Credenciais ficam somente no
secret store local protegido do Harpia — nada de variável de ambiente nem
keyring como atalho.

## Atualizando a partir do repositório

Estando dentro do próprio repositório Harpia, você pode atualizar só o runtime
Python gerenciado:

```bash
cd /path/to/Harpia
harpia update
```

O comando exige que você esteja no checkout canônico do Harpia (com os
metadados e marcadores dele) e valida o interpretador gerenciado ativo. Depois
monta um candidato num diretório neutro, roda as verificações de dependência e
importação sem herdar `PYTHONPATH`/`PYTHONHOME`, e só promove se tudo passar —
com limpeza e restauração em caso de interrupção ou falha, sempre reportadas
separadamente. Configuração, launchers, projetos, arquivos de harness e schemas
MCP não são tocados. Edição concorrente durante o update está fora da garantia
desta fase inicial Linux.

## Removendo

Para ver o que seria removido, sem apagar nada:

```bash
./uninstall.sh --dry-run
```

Para remover de verdade:

```bash
./uninstall.sh --apply
```

Pela CLI, o equivalente é `harpia uninstall --apply`.

A remoção pede confirmação explícita e é cirúrgica: preserva configurações de
harness alheias, seus projetos, modelos e recursos do Ollaya.
