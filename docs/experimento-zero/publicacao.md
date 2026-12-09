# Consolidação e publicação da baseline

Registro de 09/12/2026. A publicação preserva a sequência dos registros do Experimento Zero e fixa o commit de código da baseline. Os estudos históricos foram documentados a partir das evidências da sessão. As fases anteriores ao primeiro commit local aparecem como registros retrospectivos.

| Etapa | Referência |
|---|---|
| Diagnóstico e auditoria retrospectiva | [d5e0ea6](https://github.com/ftenorio99/fabrica-next-eval/commit/d5e0ea6) |
| Código e testes da baseline aprovada | [9f9e5c9](https://github.com/ftenorio99/fabrica-next-eval/commit/9f9e5c9d9fc3d0aaad4857dce80b7f7f999386b2), tag `experimento-zero-baseline` |
| Achados, decisões, veredito e métricas das revisões | [1ed6564](https://github.com/ftenorio99/fabrica-next-eval/commit/1ed6564) |
| Pré-registro do Experimento 001 | [b1d9693](https://github.com/ftenorio99/fabrica-next-eval/commit/b1d9693) |

## Verificação pré-publicação

O histórico destinado ao remoto foi percorrido por commit e por versão dos arquivos. A auditoria verificou caminhos, tipos de objeto, conteúdo UTF-8, links relativos, identidade de autoria com endereço GitHub noreply e a integridade do repositório com `git fsck --full --strict`. O conteúdo foi revisado para excluir caminhos de máquina, identificadores de sessões, credenciais e arquivos privados. A busca automatizada verificou padrões comuns de segredos, e-mails embutidos, UUIDs e URLs com credenciais. Os JSONL versionados foram limitados às três fixtures sintéticas, com identificadores sintéticos conferidos. A revisão do histórico cobre os objetos alcançáveis pelas referências publicadas.

As evidências históricas públicas são tabelas, resultados de validação e achados redigidos com rótulos locais ao documento. Os transcripts originais, os hashes de sessão, os mapeamentos de identidade e as saídas brutas ficaram no ambiente privado. A validação executou 14 testes offline e reproduziu o METREO #6 antes do envio, com os totais no [registro de validação](revisoes-e-validacao.md). O Experimento 001 continua sem execução.

## Recursos da consolidação

Entre os snapshots do Codex de 05:51:35 e 05:56:33 (São Paulo), a sessão registrou 2.475.599 tokens de entrada, dos quais 2.454.016 vieram de cache, e 12.360 tokens de saída, dos quais 3.383 de raciocínio. A janela cobre a consolidação documental e parte da verificação pré-publicação. Não fornece dados de consumo do benchmark.

## Evidências das próximas etapas

Cada etapa concluída acrescenta ao Git um registro do objetivo, decisões, resultados, testes, limitações, consumo disponível e referência ao commit avaliado. Ligar código e evidência com caminho versionado ou permalink de commit. Antes de enviar o histórico novo, revisar todos os objetos que passarão a ser públicos. Usar agregados e fixtures sintéticas quando a fonte original for privada.
