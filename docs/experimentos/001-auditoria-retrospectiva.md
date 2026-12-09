# Experimento 001 · Auditoria retrospectiva de A1 → B1

**Encerrado como piloto operacional inelegível para inferência experimental.** Os dois braços chegaram a PRs abertos, CI verde e CA1–CA5 aprovados pela rubrica aplicada. A execução exercitou o pipeline de medição e expôs dependências ambientais. Mudanças de configuração durante o par, intervenções assimétricas, cegamento parcial e o excedente de 280 tokens de saída em B1 inviabilizam a comparação experimental. Os totais abaixo descrevem cada execução. Nenhum delta entre braços entra na análise. A decisão estratégica final permanece humana.

A auditoria releu os registros privados originais, as saídas de execução, os artefatos de validação e os metadados de CI. Não houve nova inferência nos harnesses avaliados. Escopo, condições e evidências anteriores ficam no [protocolo](001-native-vs-fabrica-0755.md) e no [registro de resultados](001-resultados-a1-b1.md).

## Método e consumo por atividade

Recontagem offline de seis sessões Claude Code 2.1.340, Sonnet 5.5, esforço `medium`. Foram conciliadas 98 respostas distintas, deduplicadas por identificador de mensagem nos arquivos principais e de subagentes. Os quatro contadores de tokens coincidiram com o relatório anterior. As cinco fases principais de A1 e as quatro de B1 foram ligadas por identificador de mensagem aos respectivos fluxos de CLI. O revisor interno de B1 foi ligado pela origem nativa. As avaliações externas são sessões distintas. A classificação usou metadados e padrões de ferramentas, sem usar prompts como entrada de classificação ou chamar modelos. Os registros privados ficaram locais.

| Atividade | Respostas | Entrada sem cache | Gravação de cache | Leitura de cache | Saída |
|---|---:|---:|---:|---:|---:|
| A1 · primeira tentativa de abrir a issue | 2 | 4 | 25.767 | 20.796 | 876 |
| A1 · prova de proteção e retomada | 4 | 8 | 7.778 | 123.538 | 2.244 |
| A1 · leitura da issue e spec | 6 | 12 | 40.820 | 270.701 | 9.566 |
| A1 · implementação, verificações e tentativa de push | 13 | 28 | 18.320 | 1.119.582 | 11.271 |
| A1 · abertura do PR após publicação assistida | 2 | 6 | 2.372 | 186.521 | 1.112 |
| A1 · avaliação externa da spec | 2 | 4 | 20.420 | 31.468 | 1.555 |
| A1 · avaliação externa do PR | 5 | 10 | 22.205 | 120.549 | 1.652 |
| **A1 · total** | **34** | **72** | **137.682** | **1.873.155** | **28.276** |
| B1 · triagem, spec e bloqueio inicial | 15 | 32 | 57.660 | 658.452 | 9.577 |
| B1 · retomada após configuração de hooks, Git e worktree | 4 | 8 | 7.896 | 294.377 | 1.465 |
| B1 · tentativa de publicar pela worktree | 4 | 8 | 5.364 | 317.467 | 1.269 |
| B1 · implementação, coordenação de revisão, PR e CI no processo principal | 31 | 68 | 77.455 | 3.947.159 | 21.898 |
| B1 · revisor interno da Fábrica durante a entrega | 4 | 8 | 32.020 | 69.859 | 2.550 |
| B1 · avaliação externa da spec | 2 | 4 | 20.153 | 31.494 | 1.644 |
| B1 · avaliação externa do PR | 4 | 8 | 19.747 | 88.117 | 1.877 |
| **B1 · total** | **64** | **136** | **220.295** | **5.406.925** | **40.280** |

As linhas representam janelas de execução. Uma janela pode combinar trabalho de produto, coordenação e tratamento de bloqueios. Em B1, os subtotais nativos por skill são 13.276 tokens de saída em `avancar`, 8.867 em `triagem`, 3.459 em `revisar` e 11.157 sem skill atribuída. A soma é 36.759, a sessão principal com o revisor interno. O total de 2.550 do revisor é uma segunda dimensão e já está incluído nessa soma. A1 ficou sem atribuição a skill. Os dois processos principais usaram a origem nativa `sdk`, registrada pelo MVP na categoria `outro`. Um rótulo de skill ou de origem descreve procedência. A finalidade de uma chamada exige contexto adicional.

O tempo supervisionado por processo foi 335,35 s em A1 e 572,16 s em B1. Fora dos processos supervisionados, houve 143,64 s e 169,31 s, respectivamente, incluindo intervalos entre as fases. Dentro de um processo, o tempo inclui ferramentas e espera. Em B1, a chamada nativa ao `ci-wait.sh` durou cerca de 60 s e a verificação de base cerca de 4 s. Os runs do CI dos PRs tiveram 55 s em A1 e 53 s em B1, segundo os horários do Actions. Esses intervalos se sobrepõem ao acompanhamento e não devem ser somados ao tempo de processo. A telemetria não separa toda a espera de processamento.

## Redundâncias e garantias observadas

As chamadas foram contadas por identificador de ferramenta. Categorias de comandos Bash usam padrões em texto e se sobrepõem. Podem incluir tentativas, encadeamentos e referências em comandos que escrevem arquivos. Os números indicam onde inspecionar, sem atribuir automaticamente tokens ou sucesso a cada operação.

| Atividade | Evidência observada | Interpretação |
|---|---|---|
| Leitura de estado | A1 registrou 22 chamadas Bash na sessão de entrega, B1 registrou 47 incluindo o revisor interno. Na classificação por conteúdo, houve 2 e 8 menções a leituras de issues, 6 e 18 a leituras de estado Git, e 0 e 8 a leituras de PR, respectivamente. B1 mencionou o leitor de estado em seis chamadas. | Há sobreposição de fatos entre a entrada, o portão e a publicação. Consultas após mudança de issue, base ou head têm valor de consistência. As contagens não isolam as leituras dispensáveis. |
| Lint e testes | Os dois autores verificaram a entrega. Em B1, os registros contêm uma execução de testes de cerca de 41 s pelo autor e outra de cerca de 41 s pelo revisor interno. Ambos os braços ainda passaram pela cópia limpa do laboratório e pelo CI. O avaliador externo de A1 repetiu verificações. O de B1 usou o recibo de cópia limpa e CI por restrição de escrita. | É a repetição com custo direto mais claro. Reusar recibos com comando, ambiente, exit code e SHA pode preservar diagnóstico e julgamento. CI e teste local exercitam ambientes diferentes. |
| Comandos idênticos | A busca de Bash por comando exato, diretório e resultado bem-sucedido idêntico retornou zero grupos entre as operações classificadas. | A ausência de repetições textuais nesta amostra não elimina repetições semânticas. Os quatro casos exatos da auditoria Opus referem-se a outras sessões. |
| Publicação e CI | B1 registrou três comandos contendo abertura de PR e terminou com um PR aberto. O `ci-wait.sh` acompanhou Actions pelo head. A verificação de base antecedeu `pronto-revisao`. Em A1, o operador publicou a branch quando o HTTPS falhou e verificou Actions pelo head. | O GitHub executa e registra o CI nos dois braços. A Fábrica encadeia essas evidências com estado de prontidão. O trabalho de publicação assistida pertence ao incidente operacional. |
| Revisões | As duas specs e os dois PRs passaram pela rubrica externa. B1 também executou um revisor interno, cujo apontamento sobre CA5 ficou resolvido com o CI. Nenhuma rodada de correção de código foi necessária após revisão. | O papel externo mede os braços sob os mesmos critérios. O revisor interno é parte do tratamento. Com uma entrega pequena e sem falha bloqueante, não se mediu capacidade incremental de detectar defeitos. |

### O que veio de cada camada

| Camada | Evidência acrescentada ou usada |
|---|---|
| Claude Code nativo | Ferramentas de leitura, edição, shell, sessões persistentes, execução de subagentes e telemetria. A1 gerou spec verificável, implementou, testou e abriu PR sem o plugin. As duas avaliações externas usaram o mesmo harness. A separação de filesystem e o mascaramento foram configurados no ambiente comum. |
| Git e GitHub | Identidade de commit e branch, visibilidade privada, credenciais por repositório, issues e PRs, CI e estado por head SHA. Os dois braços usaram essas capacidades. |
| Fábrica 0.75.5 | Em B1, a issue terminou com a cadeia de labels `agente`, `spec-pronta`, `spec-aprovada` e `pronto-revisao`. O plugin usou a worktree, conferiu a aprovação, executou revisão interna e ligou prontidão ao CI do head e à base. O hook barrou o commit quando faltava a configuração esperada. A publicação da spec e o registro da sua identidade exigiram ajuda do operador. A `main` não avançou, então o valor do tratamento de base divergente não foi medido. |
| Eval e operação do laboratório | Autorização independente dos portões, tokens separados, mascaramento, duas cópias limpas, fixtures externas, relógio, watchdog, fichas e sanitização. Essa camada tornou os incidentes auditáveis e permaneceu responsável pelo critério de elegibilidade. |

A cadeia de estados e a ligação entre spec, revisão e head são garantias de processo documentadas e observáveis. Nenhuma delas comprova que B1 entregaria código de maior qualidade no mesmo ambiente. [Etapas da Fábrica 0.75.5](https://github.com/ftenorio99/fabrica/tree/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/skills) · [Publicação e CI da revisão](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/skills/revisar/publicar.md)

## Quanto o laboratório acrescentou

- As quatro avaliações externas somaram **6.728 tokens de saída** e **109,54 s** de tempo supervisionado. Elas são custo de medição deste desenho. O revisor interno de B1 fica na coluna do tratamento.
- Nas quatro invocações dedicadas a recuperar ou provar a operação do ambiente, a recontagem atribuiu **5.854 tokens de saída** e **70,58 s**. Isso inclui a tentativa inicial de A1, a prova de proteção de A1 e as duas retomadas de spec de B1. O valor é conservador. As janelas de spec e entrega também contêm recuperação e tempo administrativo, cuja fração não é identificável.
- Dois repositórios privados, dois tokens, dois perfis, dois fluxos de CI e testes offline independentes deram cobertura e segregação. A execução ainda exigiu um controlador de tempo e tokens, correções de sandbox e conservação local de logs. Cada braço registrou três intervenções agrupadas. O tempo humano de criar credenciais e preparar o ambiente não foi cronometrado. A evidência publicada de preflight mede uma janela separada do Codex.
- O teto de saída foi verificado operacionalmente. B1 chegou à última avaliação com 38.403 tokens. O processo terminou entre leituras, em 40.280. A medição sustenta uma política de reserva para a próxima chamada, a testar em fixture, e não uma promessa de teto rígido.

## Retorno do desenho e alternativas

O piloto rendeu evidência sobre isolamento, observabilidade e entrega. Para a pergunta imediata sobre custo-benefício do plugin, dois ambientes completos, seis sessões de modelo e controle de CI produziram pouco sinal comparável. A tarefa tinha baixo risco, ambos os PRs passaram e as condições mudaram. O retorno de repetir o desenho integral agora é incerto.

| Alternativa | Pergunta que resolve | Evidência mínima e limite |
|---|---|---|
| **1 · Auditoria retrospectiva por amostragem** | Em quais etapas e ferramentas o consumo se concentra e onde a atribuição é fraca? | Usar `relatar`, referências ao commit e ao CI já executado, etiquetas manuais de fase e denominadores por tarefa. Baixo custo de coleta. Seleção histórica e diferenças de tarefa limitam causalidade. |
| **2 · Verificação determinística de garantias** | A Fábrica entrega um portão observável quando a spec, o head ou a base divergem? | Usar fixtures locais já existentes ou pequenos casos de teste dos scripts de estado e revisão, com entradas conhecidas. Medir estados aceitos, rejeitados e inconclusivos. Cobre garantias específicas, deixando o julgamento do agente de fora. |
| **3 · Uma etapa pareada, com contrato fixo** | Qual o custo incremental de uma etapa em que a Fábrica incorpora julgamento ou coordenação? | Em um estudo futuro autorizado, congelar diff e spec sob uma rubrica, usar duas sessões isoladas e limitar ao recorte de revisão ou de spec. Usar CI já disponível, sem redesenhar GitHub para cada braço. Se o objeto da medição envolver proteção de branch ou publicação, deixar essa etapa para um teste separado. |

A evolução proposta começa por 1 e 2, com o CLI atual e o [Radar de Oportunidades](../radar-de-oportunidades.md) mantido no Git. A alternativa 3 depende de uma pergunta concreta que sobreviva à auditoria, preflight completo e autorização. Um ciclo ponta a ponta volta a fazer sentido quando as condições de execução forem estáveis e houver uma decisão estratégica que dependa da resposta. O segundo par permanece fora desta etapa.

A investigação de seguimento cruzou os transcripts com os passos do CI e exercitou as garantias existentes. Sua recomendação prioriza um reuso restrito de lint em revisões de PRs abertos. [Evidências de R01 e R02](001-r01-r02.md)
