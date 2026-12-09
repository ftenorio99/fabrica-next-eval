# Revisões e validação do MVP

Este registro vincula os eventos históricos ao [commit da baseline corrigida](https://github.com/ftenorio99/fabrica-next-eval/commit/9f9e5c9d9fc3d0aaad4857dce80b7f7f999386b2). Os diagnósticos e a auditoria retrospectiva estão no commit documental `d5e0ea6`. O desenvolvimento inicial e a primeira revisão ocorreram antes do primeiro commit local. O histórico público registra sua sequência, evidências e decisões sem atribuir SHAs inexistentes às versões intermediárias.

## Entrega inicial e revisão independente

O MVP reproduziu o caso METREO #6 e passou oito testes iniciais. A revisão independente contou de novo os registros JSONL, por mensagem e requisição, sem importar o agregador. Confirmou 170 respostas do processo principal e 92 de revisores, somando 424.768 tokens de saída. O veredito inicial permitia uso descritivo com cobertura conferida e considerava a comparação ainda despreparada.

| Achado | Evidência e efeito antes da correção | Decisão e verificação |
|---|---|---|
| P1 · Subagentes ausentes passam como cobertura suficiente | Com apenas o arquivo principal do METREO #6, a saída passou de 424.768 para 291.960 e as respostas de 262 para 170, sem aviso. O principal continha quatro retornos de agente com identificador nativo. Na fixture, remover um subagente reduziu o delta de saída de +7 para +1, com o par ainda marcado comparável. | Relacionar invocação, retorno e arquivos esperados. Arquivo esperado ausente ou vazio torna a cobertura parcial e suprime os deltas de consumo afetados. A leitura histórica isolada passou a sinalizar quatro fontes ausentes. |
| P1 · Duas exportações da mesma sessão passam como par | Acrescentar um evento de metadados modificou o hash do arquivo, mas manteve o identificador e todas as respostas. A comparação aceitou o par com delta zero. | Derivar uma impressão digital da sessão sem emitir o identificador original. Detectar duas exportações da mesma sessão e suprimir deltas desse par. |
| P2 · A ficha pode contradizer o transcript | Inverter as fichas da fixture colocou eventos explícitos da Fábrica no braço nativo sem alerta. Versões distintas do Claude Code presentes nos eventos também foram aceitas com versões iguais nas fichas. | Sinalizar contradição positiva de uso da Fábrica ou versão do harness e registrar se o valor foi observado, parcialmente observado, declarado, divergente ou ausente. |
| P2 · Um fragmento espelhado muda a origem | Um fragmento principal espelhado no arquivo de um subagente conservou o total deduplicado, mas mudou a partição de `principal` para `outro` apesar de `repl_main_thread` no registro nativo. | Dar precedência ao `querySource` inequívoco e usar o diretório de subagente como evidência auxiliar. |

Durante a reavaliação, o revisor reproduziu um **P1 residual**. Uma chamada de subagente sem retorno, um retorno sem a chamada ou um retorno agrupado com outro resultado ainda podiam passar sem cobertura parcial. A correção preserva o identificador nativo do agente mesmo em retorno agrupado e declara indeterminada uma associação inconclusiva. A revisão final verificou cinco casos, incluindo dois agentes no mesmo agrupamento, e observou par incompatível e delta indisponível em todos os casos com fonte ausente ou vínculo inconclusivo.

**Veredito final da revisão independente.** Apto no escopo do MVP, com os quatro achados corrigidos e nenhum bloqueador observado. Um arquivo cortado sem marca de truncagem pode continuar com aparência válida. A contagem cobre as chamadas observáveis e não representa o custo faturado.

## Evidências de validação

- As [fixtures sintéticas](../../tests/fixtures) têm totais independentes conhecidos. O par de referência é 13 → 20 tokens de saída, delta +7. Os testes cobrem também deduplicação, lacunas, dados incompatíveis, origem nativa, privacidade e os casos de cobertura relatados acima.
- `PYTHONDONTWRITEBYTECODE=1 python3 -W error::ResourceWarning -m unittest discover -s tests -v` passou nos 14 testes. Uma revalidação durante a consolidação levou 0,171 s.
- O [verificador local do METREO #6](../../tests/verify_metreo6.py) confirmou cinco arquivos, 262 respostas Opus 5.5 High, 263 fragmentos repetidos, 566 tokens de entrada sem cache, 1.674.663 de gravação em cache, 42.469.472 de leitura de cache e 424.768 de saída. Os quatro revisores responderam por 92 chamadas e 132.808 tokens de saída. Na consolidação, o CLI completou a leitura em cerca de 0,154 s. A fonte privada é necessária para repetir a verificação histórica. Os testes sintéticos rodam apenas com o conteúdo público.
- A mudança para o esquema 2 incorpora evidências de sessão, de cobertura e das condições do harness. Os relatórios do esquema 1 podem ser regenerados a partir das fontes locais.

## Recursos nas etapas concluídas

Os contadores abaixo vêm de snapshots nativos do Codex em 09/12/2026, horário de São Paulo. Entrada em cache é parte da entrada total. Raciocínio é parte da saída. As janelas terminam no snapshot indicado. O contador isolado do revisor inclui contexto herdado e não deve ser somado ao da sessão principal como medida independente de faturamento.

| Etapa medida | Janela | Entrada total | Entrada em cache | Saída | Raciocínio |
|---|---|---:|---:|---:|---:|
| Implementação inicial | 05:33:19–05:38:54 | 1.027.411 | 1.011.840 | 15.913 | 2.767 |
| Correções e validação | 05:43:29–05:49:03 | 1.971.060 | 1.959.296 | 11.812 | 2.519 |
| Nova revisão independente | 05:47:01–05:48:36 | 1.638.904 | 1.623.040 | 3.005 | 1.028 |

O diagnóstico, a auditoria de Opus e a primeira revisão não têm uma janela de telemetria isolada publicada. Nenhuma das validações iniciou inferência em outro harness.
