# Contribuindo para o Harpia

🇬🇧 [English](CONTRIBUTING.md) · 🇧🇷 [Português](CONTRIBUTING.pt-BR.md) · 🇫🇷 [Français](CONTRIBUTING.fr.md)

Para contribuir com o Harpia, você precisa ter uma instalação funcionando dele
— e isso não é detalhe: pull requests só são aceitos quando apontam para uma
tarefa do Harpia que foi assinada e promovida na sua cópia do projeto, seguindo
o protocolo de tarefas descrito abaixo.

## Preparando sua cópia

Instale o runtime gerenciado e prepare seu checkout:

    ./install.sh --dry-run
    ./install.sh --apply
    harpia dev setup

O `harpia dev setup` deixa tudo pronto para trabalhar: materializa o perfil
curado de agentes contribuidores (e suas skills) no harness da sua configuração
global e cria a identidade local desta cópia. Essa identidade é estado local da
sua máquina — fica no gitignore de propósito e nunca deve entrar num pull
request.

O que você precisa ter: Linux, Python 3.11–3.15 e um harness suportado
(OpenCode, Codex ou Claude Code).

## Regras do jogo

- Tudo em inglês: código, comentários, testes, tarefas, contexto e mensagens
  de commit.
- Uma tarefa por mudança — e o diff precisa caber dentro do escopo e dos
  arquivos que a tarefa declarou.
- Decisão confirmada não se muda calado. Se a sua mudança precisa alterar
  algo em `.harpia/context/decisions.md`, declare isso no pull request como
  proposta de mudança de decisão.
- Nada de segredos, credenciais reais ou chamadas de verdade a provedores
  externos nos testes: use transportes simulados ou injetados.

## Como funciona o ciclo

Você não roda esse ciclo na mão. O perfil instalado pelo `harpia dev setup`
já traz os agentes que fazem isso por você: abra uma sessão no seu harness com
o agente architect, descreva o que você quer contribuir — e ele conduz o
processo: assina a tarefa, seleciona os gates, delega a implementação, roda as
revisões independentes e segue até a promoção, parando só onde a sua decisão é
necessária: autorizar a tarefa, escolher gates quando a seleção pede a sua
escolha, e dar o destino final aos findings da revisão.

E o detalhe que liga tudo ao pull request: só uma tarefa promovida gera o
arquivo arquivado e o bundle de findings que o PR precisa referenciar.

## Abrindo o pull request

- Nomeie a branch como `task/<task-id>` — uma tarefa por branch.
- O PR precisa conter: as mudanças de código e testes, dentro do escopo; a
  tarefa arquivada em `.harpia/tasks/past/<date>-<task_id>.md`; o bundle de
  findings em `.harpia/tasks/past/findings/<task_id>/`; e as atualizações de
  `.harpia/context/**` produzidas pela sua revisão final de contexto.
- O PR **não** pode conter estado local da sua máquina:
  `.harpia/project.yml`, `.harpia/tasks/current.md`, `.harpia/tasks/future/*`
  nem os diretórios de materialização do harness.
- Preencha o template do PR e pronto. O resto — status, escopo, arquivos
  permitidos, verificação, findings, disposição — já está registrado na
  assinatura e no arquivo da tarefa; o template não repete nada disso.

## O que o mantenedor confere antes do merge

Seja transparente sobre um limite: o registro da tarefa que você envia foi
produzido pela sua instância local, e o mantenedor não tem como verificá-lo
contra a instância dele. Então, antes de qualquer merge, ele:

1. valida o cabeçalho da tarefa e o status `promoted`;
2. confere se o diff cabe no escopo declarado;
3. revisa as mudanças de decisões e de contexto — decisão confirmada só muda
   com registro explícito do mantenedor;
4. **reexecuta a suíte completa de testes** no candidato a merge. A evidência
   que veio no PR nunca substitui essa rodada;
5. registra a disposição e mergeia — ou pede ajustes.

## Dúvidas

Abra uma issue no GitHub antes de começar, em vez de sair implementando.
