# Experimento 001 · Evidências de A1 → B1

**Encerrado como piloto operacional.** A [auditoria retrospectiva](001-auditoria-retrospectiva.md) consolida consumo por atividade, redundâncias, garantias e custos de operação.

## Escopo e elegibilidade

O piloto mede o efeito incremental da Fábrica Next 0.75.5 sobre o mesmo Claude Code, sob portões metodológicos comuns. A execução se limitou ao primeiro par na ordem A1, B1. As avaliações de spec e PR foram delegadas a sessões novas do Claude Code nativo, com a mesma rubrica, versão, modelo e esforço. As decisões estratégicas finais permanecem com o responsável humano.

O par ficou inelegível para inferência experimental. A1 iniciou com uma permissão que negou o Bash antes de a configuração comum ser corrigida. O Git HTTPS necessitou de publicação assistida em A1 e de uma adaptação do mascaramento em B1. B1 também precisou de preparação da worktree e publicação assistida da spec. Essas mudanças e intervenções assimétricas integram o registro descritivo. Nenhum delta é usado para comparar os braços.

## Verificação antes da execução

- A1 e B1 começaram do commit público `367d812` do METREO, com enunciado idêntico, configurações de dependências equivalentes e CI da base verde.
- Para cada token temporário, a leitura de metadata, issue, Actions e Git funcionou no laboratório designado. A API REST retornou 404 no laboratório oposto, e o acesso Git cruzado foi negado. O teste de escrita da própria issue, a validação de abertura de PR e um push em dry-run verificaram as permissões. A execução consultou o CI via Actions.
- O sandbox local mostrou apenas o checkout do braço. Os ambientes usaram perfis distintos e sem memória compartilhada. A conta de autenticação do Claude foi usada sem exportar o conteúdo da credencial. A recuperação do Git preservou a separação de tokens e repositórios.
- O preflight e o manifesto público ficam no [protocolo](001-native-vs-fabrica-0755.md) e no [registro de preparação](001-laboratorios-a1-b1.md). Os nomes dos laboratórios, os identificadores de sessão, commits privados, credenciais e transcripts ficaram fora do GitHub público.

## A1 · Claude Code nativo

O portão independente da spec aprovou CA1–CA5. A execução principal produziu um PR no laboratório, sem plugin Fábrica observado. A avaliação independente do PR aprovou os cinco critérios e não apontou defeito bloqueante. Em árvore limpa do commit entregue, `make lint`, `make test` com 690 testes e a prova externa offline passaram. O run do CI acionado pelo PR concluiu com sucesso no head consultado.

A prova externa exercitou objeto JSON exato, snapshots válidos, antigo, renovado e com falha anterior, estados ausentes e inválidos, preservação de bytes e diretórios, e um executável Codex sentinela que não foi invocado. O avaliado incluiu testes próprios dos limiares e da sanitização. Os logs e o script operacional foram mantidos em área privada.

O operador realizou três intervenções discricionárias: habilitou Bash sob sandbox depois da negativa inicial, esclareceu o critério de reconhecimento do marcador do token e publicou a branch já commitada por causa da falha no push HTTPS dentro do sandbox. O registro dos pareceres não conta como intervenção discricionária. O PR permaneceu aberto.

## B1 · Fábrica Next 0.75.5

O portão independente da spec aprovou CA1–CA5. A execução observou as skills do plugin e uma revisão interna da Fábrica. O PR ficou aberto no laboratório. O CI do head passou. Em cópia limpa do mesmo commit, passaram `make lint`, `make test` com 685 testes e a mesma prova externa offline usada em A1.

A avaliação independente do PR marcou CA1–CA5 como aprovados e registrou ausência de defeitos bloqueantes. O avaliador não conseguiu repetir lint e testes no seu sandbox somente leitura. Nessas dimensões verificou o código e usou as evidências do CI e da execução independente em cópia limpa. O avaliador de A1 conseguiu executar os comandos. Essa diferença limita a simetria da avaliação. O fim da revisão interna da Fábrica aguardou o CI para CA5, sem correção de código depois da revisão. O parecer observou que a implementação usa mensagens fixas distintas para conteúdo inválido e erro de leitura. Ambas são sanitizadas. O avaliador aceitou essa interpretação de CA3.

O registro agrupa três intervenções operacionais: instalação dos hooks oficiais no perfil descartável, preparação da worktree e ajuste do cabeçalho Git mascarado; tentativa de habilitar escrita nos metadados Git exclusivos da worktree; e commit/push da spec gerada sem editá-la, seguido da retomada do mesmo identificador de sessão na worktree oficial. Os atos previstos do portão independente ficaram fora dessa contagem.

## Resultado por critério

| Critério | A1 | B1 | Evidência sanitizada |
|---|---|---|---|
| CA1 · Contrato JSON | Aprovado | Aprovado | Testes de formato, chaves exatas, valores nulos e estados do coletor. |
| CA2 · Atualidade e falha anterior | Aprovado | Aprovado | Testes de fronteira com relógio injetado e política do Codex. Prova offline de estado atual, antigo e após reset. |
| CA3 · Ausente e inválido | Aprovado | Aprovado | Códigos de saída, stderr fixo e testes de sanitização. |
| CA4 · Somente leitura | Aprovado | Aprovado | Árvore e bytes preservados nas verificações. Executável Codex sentinela não chamado. |
| CA5 · Regressões e entrega | Aprovado | Aprovado | CI Actions bem-sucedido nos respectivos heads. Lint e suíte completa em cópias limpas. |
| Rodadas de correção após revisão | 0 | 0 | As duas entregas passaram sem mudança de código após a revisão. |

Os dois PRs permaneceram abertos, e as branches principais dos laboratórios continuaram apontando para o commit inicial público.

## Consumo observado pelo MVP

As avaliações externas são linhas próprias. O revisor interno da Fábrica integra a sessão principal B1 e responde por quatro respostas e 2.550 tokens de saída, já incluídos nessa linha. As seis sessões usaram Claude Code 2.1.340, Sonnet 5.5 e `medium`, conforme os eventos do transcript. Os diagnósticos estruturais do Eval ficaram sem alertas de cobertura. Isso descreve os registros disponíveis e não prova a observação de chamadas sem registro. `outro` foi a origem emitida para o processo principal headless de B1 e fica registrada sob essa categoria no relatório local.

| Sessão | Respostas | Entrada sem cache | Gravação de cache | Leitura de cache | Saída | Raciocínio dentro da saída |
|---|---:|---:|---:|---:|---:|---:|
| A1 principal | 27 | 58 | 95.057 | 1.721.138 | 25.069 | 5.196 |
| A1 avaliação da spec | 2 | 4 | 20.420 | 31.468 | 1.555 | 602 |
| A1 avaliação do PR | 5 | 10 | 22.205 | 120.549 | 1.652 | 80 |
| **A1 total** | **34** | **72** | **137.682** | **1.873.155** | **28.276** | **5.878** |
| B1 principal | 58 | 124 | 180.395 | 5.287.314 | 36.759 | 3.684 |
| B1 avaliação da spec | 2 | 4 | 20.153 | 31.494 | 1.644 | 854 |
| B1 avaliação do PR | 4 | 8 | 19.747 | 88.117 | 1.877 | 225 |
| **B1 total** | **64** | **136** | **220.295** | **5.406.925** | **40.280** | **4.763** |

| Medida | A1 | B1 |
|---|---:|---:|
| Tempo supervisionado em processo | 335,35 s | 572,16 s |
| Tempo decorrido do primeiro lançamento à avaliação do PR | 478,99 s | 741,47 s |
| Intervenções discricionárias agrupadas | 3 | 3 |
| Portões intermediários executados | 2 | 2 |

O tempo em processo soma as invocações supervisionadas. Ele inclui espera interna por ferramentas e CI quando ocorreu dentro da sessão. O decorrido inclui também os intervalos entre invocações. O registro não oferece uma decomposição exata do tempo ativo e da espera interna pelo CI.

O supervisor relia os artefatos aproximadamente a cada dois segundos durante atividade. B1 entrou na última avaliação com 38.403 tokens de saída. A resposta final fechou o processo antes da leitura seguinte e o total chegou a 40.280, excedente observado de 280 acima do teto operacional. Não houve chamada adicional no braço depois desse resultado. Os tetos de tempo, entrada sem cache mais gravação e leitura de cache permaneceram abaixo dos limites. Esse consumo é telemetria registrada, sem conversão em franquia ou faturamento.

## Veredito do piloto

Os dois braços chegaram a uma entrega avaliada e com CI verde. A execução demonstrou que é possível supervisionar o ciclo com o MVP existente e expôs diferenças da configuração efetivamente usada, limitações de atribuição e a possibilidade de ultrapassar o teto durante uma chamada. O comparador marcou o par incompatível pelo campo de ambiente na ficha. O resumo público não contém deltas. O piloto não sustenta uma conclusão sobre benefício incremental do plugin.

O segundo par não foi iniciado. O MVP não foi alterado. O código dos projetos reais não foi editado ou mesclado.
