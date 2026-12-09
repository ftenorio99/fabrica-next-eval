# Auditoria retrospectiva do Opus 5.5 High

Janela de 26/11 a 09/12/2026, horário de São Paulo. A análise local cobriu 645 arquivos Claude Code de projetos recentes, incluindo subagentes. Selecionou `claude-opus-5-5` com `perTurnEffort=high` e deduplicou os registros por mensagem e requisição. A amostra passou de 6.750 fragmentos a 3.156 respostas em 29 sessões.

## Resultado observado

A ordem usa tokens de saída e mantém as categorias de cache separadas. Os identificadores abaixo são rótulos deste documento.

| Caso | Trabalho | Saída | Cache gravado | Cache lido |
|---|---|---:|---:|---:|
| A01 | Auditoria da Fábrica concentrada na #262 | 742.369 | 2.132.677 | 150.398.640 |
| A02 | METREO #6, coletor do Codex CLI | 424.768 | 1.674.663 | 42.469.472 |
| A03 | Fábrica #262, trabalho na worktree | 370.890 | 1.227.055 | 49.802.084 |
| A04 | Skopia #64, carrossel e navegação da Cabine v2 | 260.391 | 1.500.754 | 56.368.497 |
| A05 | Skopia #63, fundações da Cabine v2 | 243.938 | 971.321 | 50.612.255 |
| A06 | Skopia #65, painel Hoje | 181.986 | 1.139.861 | 47.740.054 |
| A07 | METREO #8 | 179.988 | 996.616 | 28.883.205 |
| Total das 29 sessões | 3.156 respostas | 3.390.688 | 13.787.513 | 587.154.734 |

As sete sessões somaram 71% da saída observada. A entrada sem cache totalizou 6.620 tokens. A leitura de cache representou 97,7% da entrada registrada. O Antigravity tinha três conversas recentes da Fábrica com o identificador do mesmo modelo e esforço, mas o significado dos contadores por chamada não foi validado. O ranking usa o Claude Code. O histórico não permite estimar franquia marginal ou faturamento.

## Uso observado e hipóteses

| Evidência observada | Hipótese para avaliação |
|---|---|
| A01 teve 637 respostas no processo principal, sem atribuição nativa a skill, seis compactações, 188 chamadas Bash classificadas como lint ou testes e 42 comandos com referência a `review-execution.py`. | Agrupar verificações determinísticas e transmitir um resumo por caso pode deixar mais contexto disponível para análise de exceções. A contagem de comandos não mede desperdício. |
| Em A02, o log atribuiu 93.613 tokens de saída a implementação, 38.981 a spec e 8.294 a triagem. Quatro revisores consumiram 132.808 tokens. Atribuição por etapa e por origem se sobrepõem. A Fábrica 0.75.5 encadeia skills preservando modelo e esforço. | Restringir High a decisões ambíguas ou de risco pode reduzir consumo. O efeito na qualidade ainda não foi medido. |
| Em A04–A06 houve quatro repetições verificadas de `git diff` ou `git status` com comando e resultado idênticos. As instruções de implementação e revisão da Fábrica pedem lint e testes. | Passar ao revisor evidência verificável do mesmo commit e ambiente pode reduzir leituras repetidas. O julgamento independente continua necessário. A economia de repetir menos testes não foi medida. |

## Reuso e escolha do MVP

O METREO já possui coletores de franquia via statusline do Claude Code e app-server do Codex, com procedência e disponibilidade no contrato de snapshot. Ingestão de tokens e a avaliação do `ccusage` estavam planejadas no METREO. A Fábrica tinha um leitor histórico de uso por etapa que serviu de referência para lidar com mensagens duplicadas e subagentes.

O MVP aprovado foi um CLI offline para relatar uma execução Claude Code e comparar duas fichas com resultados de aceite, CI e intervenções. O aceite inicial consistia em reproduzir A02 sem exportar conteúdo bruto. Essa escolha evita implementar outro coletor de franquia e deixa a orquestração de benchmarks fora do CLI.
