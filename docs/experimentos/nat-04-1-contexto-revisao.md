# Continuidade da NAT-04.1 · Contexto de implementação e revisão

## Decisões

- O encerramento do Experimento 001 está em `main` pelo [merge commit 09416a8](https://github.com/ftenorio99/fabrica-next-eval/commit/09416a8c51bbccbedb6757b16d6a824d1e9d150c), que preserva o head verificado `4c3c5bf` como segundo pai. A simulação de merge ficou sem conflito e os 14 testes do Eval passaram antes da integração.
- A recomendação anterior de reutilizar lint fica adiada. O caso elegível era restrito a PR já aberto com passo confiável e disponível no head. O retorno ainda não justifica mexer no caminho de verificação. [Investigação R01 e R02](001-r01-r02.md)
- A próxima simplificação proposta é **resolver o revisor registrado antes de ler sua definição em texto e carregar as instruções de publicação somente quando a etapa for alcançada**. Esta auditoria não alterou a Fábrica nem o Eval.

## Ponto de partida

A NAT-04.1 original cobriu `avancar`, `triagem` e `spec`: classificação de estado com coleta mínima, leitura seletiva e regras condicionais fora do corpo principal. O PR da Fábrica relata, em seu recorte controlado no Antigravity, crescimento de janela de 41.295 para 29.013 tokens. O número de 151.753 tokens do METREO #6 no texto da spec é uma observação anterior e de outro recorte. Nenhum dos dois é uma previsão de ganho em implementação ou revisão. [SPEC-290](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/specs/SPEC-290.md) · [PR da NAT-04.1](https://github.com/ftenorio99/fabrica/pull/291)

A auditoria usou a Fábrica 0.75.5 em `e6766dc`, o transcript existente de B1 e evidências anteriores do Experimento Zero. B1 permanece inelegível para inferência. A leitura foi offline, sem chamar modelos. Os números abaixo são tamanhos em bytes e contagens de eventos deduplicados. Eles não medem tokens faturados, ocupação da janela ou economia causal.

| Corpo estático na Fábrica 0.75.5 | Bytes |
|---|---:|
| `skills/implementar/SKILL.md` | 17.038 |
| `skills/revisar/SKILL.md` | 19.010 |
| `agents/revisor.md` | 13.724 |
| `skills/revisar/publicar.md` | 15.641 |

## O que entrou no contexto e o que cada leitura acrescenta

| Superfície | Evidência | Diagnóstico |
|---|---|---|
| Implementação | B1 registrou uma saída de leitura de **17.037 B** de `implementar/SKILL.md`. A skill mantém no corpo os detalhes de consulta de biblioteca, prova de bug, telas e assinaturas de ambiente. Sua regra de biblioteca repete a ordem estática usada na spec. A demanda de B1 era uma funcionalidade CLI sem telas. | O tamanho carregado é observável. Parte do conteúdo serve a casos condicionais ausentes. A spec, as regras aplicáveis e o código que muda ainda precisam ser compreendidos. A movimentação de vários blocos fica para depois do recorte focal, com paridade de empacotamento e gatilhos explícitos. |
| Coordenação de revisão | Uma única chamada Bash deduplicada retornou **25.484 B** combinando `publicar.md` e parte de `agents/revisor.md`, antes da chamada `Agent` para `fabrica:revisor`. A saída contém todas as 64 linhas longas identificadas no guia de publicação e 25 de 50 no agente. O prompt enviado ao revisor tinha **837 B** e não transcrevia seu corpo integral. | O coordenador carregou material que o agente registrado já possui e antecipou instruções de publicação. Mover os arquivos para fora da skill já foi feito em parte. Falta explicitar o momento da leitura e quais seções o caminho ativo exige. Os 25.484 B são material carregado, não uma estimativa de bytes líquidos evitáveis. |
| Checagens e estado | A aprovação usa `issue-state.py spec-approved`. A associação de PR usa `issue-state.py pr`. O CI usa `ci-wait.sh` e a base usa `base-drift.sh`. Rechecagens de B1 e fixtures já cobriram spec alterada, head antigo ou inválido, CI pendente e alterações de base. | O coordenador deve consumir o resultado estruturado e a precondição de parada, consultando explicações só quando necessário. Consultas frescas antes de publicar ou aplicar prontidão seguem necessárias quando o estado pode ter mudado. [R02](001-r01-r02.md#r02--quais-garantias-já-têm-verificação) |
| Agente revisor | O revisor interno de B1 recebeu a identidade do trabalho, leu a issue e executou quatro chamadas Bash. As saídas associadas a comandos de diff e histórico somaram **17.428 B de texto** em duas chamadas. O corpo do agente já exige inspeção do histórico de testes, CI e configurações para detectar mudanças feitas e desfeitas. | Diferenças grandes podem ser lidas por arquivo e grupo de mudanças. Um recorte inicial por `--stat` ou `--name-only` organiza a inspeção, com expansão para cobrir os CAs e os commits sensíveis. A segunda leitura pode ter informação distinta. O volume, sozinho, não comprova repetição dispensável. |

No caminho nativo, o Claude Code recebeu o identificador do agente e executou o subagente com a definição registrada. O OpenCode documenta o mesmo princípio no adaptador. O Antigravity registra seu próprio arquivo de agente. A seleção por registro e o carregamento por intervalo já usam recursos do harness. Um revisor nativo genérico precisa receber o contrato canônico. Sem revisor elegível ou com parecer parcial, a publicação continua pendente. [Chamada do revisor](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/skills/revisar/SKILL.md#L88-L106) · [Adaptador OpenCode](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/opencode/README.md)

## Menor simplificação recomendada

**Começar pelo handoff em `skills/revisar/SKILL.md`.** O coordenador determina primeiro se o revisor registrado está disponível. Quando estiver, chama-o diretamente e passa issue, referência da spec aprovada, head/base, worktree e ponteiros para evidências aplicáveis. A definição textual fica para o fallback genérico. O coordenador consulta apenas a subseção de publicação exigida pelo estado corrente, inclusive a de rascunho ou CI pendente quando essa rota é acionada antes da revisão.

Essa mudança focal corrige uma oportunidade observada sem dividir o agente em novos arquivos, inventar um formato de recibo ou mudar o fluxo. O ponto de decisão fica antes de qualquer leitura antecipada. Uma chamada curta de subagente continua suficiente para transportar identidade e evidências. O revisor mantém sua própria rubrica, verifica os artefatos de modo independente e pode ampliar a leitura. Permanecem a aprovação vinculada à spec, o vínculo com a worktree, as proteções, as assinaturas de ambiente, a prova de bug quando aplicável, o parecer por CA, a invalidação por novo head e os portões de CI, base e publicação.

**Verificação futura, sem benchmark novo:** em uma fixture de fluxo nativo, a rota ativa chega à chamada do revisor sem abrir seu arquivo pelo coordenador nem carregar publicação antes de precisar dela. A rota genérica carrega os critérios canônicos. A rota sem revisor ou com retorno parcial conserva o rascunho. A rota de CI pendente ainda lê as instruções necessárias e mantém a negativa diante de head divergente. Conferir ferramentas e empacotamento nos adaptadores existentes. O replay da sequência de operações de B1 pode demonstrar a leitura evitada. Ganho em tokens continua hipótese.

O próximo recorte possível é limitar a recuperação inicial de contexto em `implementar` e no revisor, reaproveitando o padrão da NAT-04.1: buscar símbolos e arquivos antes de abrir docs extensos, ler ADRs pelo requisito que se está verificando e expandir diante de impacto transversal ou falta de evidência. A prova de bug e as telas já têm gatilhos funcionais. Tirar seus detalhes do corpo carregado só vale se o teste contratual provar que continuaram acessíveis nos caminhos correspondentes.

## Verificações desta auditoria

Na cópia descartável de `e6766dc`, `test-otimizacao-contexto.sh` passou 49 casos, `test-regras-etapas.sh` passou 78 e `test-skill-frontmatter.sh` passou 72 verificações depois de alinhar a referência local de `origin/main`. Esses testes cobrem o estado vigente. As rotas acima são critérios de uma eventual alteração, ainda não implementada. Nenhum benchmark foi executado.
