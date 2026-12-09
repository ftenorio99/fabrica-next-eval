# Experimento 001 · Preflight de A1 → B1

**Estado em 09/12/2026: execução não iniciada.** A1 e B1 são as duas execuções autorizadas, nessa ordem. A estimativa de interesse é o efeito incremental do plugin Fábrica sob portões metodológicos comuns. O segundo par está fora desta autorização.

Este é o registro público sanitizado do preflight. O [protocolo pré-registrado](https://github.com/ftenorio99/fabrica-next-eval/blob/b1d9693fafe7303dfab2c487a56c9b8d435d904f/docs/experimentos/001-native-vs-fabrica-0755.md) fixa a demanda e os cinco critérios. O [protocolo atualizado](001-native-vs-fabrica-0755.md) registra a limitação ao primeiro par e a interpretação do resultado.

| Condição | Evidência | Estado |
|---|---|---|
| Árvore inicial, ambiente e dependências | [METREO em 367d812](https://github.com/ftenorio99/metreo/commit/367d812bb89dc02ca5e235730e21584e3c4b4f53), Python 3.14.4 e uv 0.13.13. Em cópia descartável, `make install` com lockfile congelado e cache offline, `make lint` e `make test` passaram. O pytest executou 660 testes. | Verificada para a base local. Os 660 resultados não avaliam CA1–CA5 da demanda experimental. |
| Harness, modelo e esforço | CLI 2.1.340 disponível e conta Claude autenticada no perfil padrão. O identificador `claude-sonnet-5-5` consta na documentação. Logs históricos de CLI 2.1.339 contêm 162 registros de assistente com esse modelo, esforço `medium` e uso presente. | Versão local e identificador verificados. O uso efetivo na sessão 2.1.340 do laboratório permanece sem observação. |
| Plugin | O arquivo fonte do [commit e6766dc](https://github.com/ftenorio99/fabrica/commit/e6766dc656f4f258a0f753a252573dd7e7d1b0cb) declarou 0.75.5 e passou no validador nativo sem erros ou avisos. O inventário temporário mostrou `avancar` e `revisor`. No perfil habitual, uma configuração por sessão desativou a Fábrica na listagem sem alterar a instalação. | Controle do tratamento validado sem inferência. |
| Separação local | O perfil descartável sem credencial iniciou desautenticado. Uma prova em sandbox descartável com a conta autorizada em montagem somente leitura confirmou autenticação e ocultou o checkout original e um marcador do outro ambiente. | A fronteira local e a leitura da conta funcionaram na prova. A proteção de credenciais para ferramentas do agente e o isolamento completo da rodada ainda precisam ser exercitados no lançamento final. |
| Independência no GitHub | A autenticação disponível da CLI declarou escopo amplo de repositório. A prova de filesystem não limita as operações dessa identidade no GitHub. Não foi configurado acesso que permita a cada braço usar seu laboratório privado e impeça acesso ao laboratório do outro. | Pendente. A credencial ampla não foi entregue aos braços. |
| Supervisão do consumo | Os 14 testes do Eval passaram. Um processo substituto foi interrompido em cinco provas com fixtures: saída, entrada mais gravação, cache lido, tempo ativo e cobertura insuficiente. Na fixture completa, o leitor contou saída 20, entrada sem cache mais gravação 15 e cache lido 15. A remoção do subagente esperado sinalizou perda de cobertura. | Leitor e interrupção validados com dados sintéticos. A cadência de emissão e a cobertura ao vivo da sessão experimental não foram comprovadas. |
| Portões e avaliação independente | A rubrica e os limites estão congelados no protocolo. Foi solicitada indicação da pessoa que avaliará as specs e os PRs nos portões humanos. | Pendente de confirmação. A aprovação do desenho não avalia artefatos ainda inexistentes. |

O watchdog da rodada deve acompanhar tempo ativo e decorrido, reler o transcript e conferir os três limites de tokens com cobertura íntegra, após cada transição e em até cinco minutos em fases longas. Um limite atingido interrompe o grupo de processos. Perda de telemetria pausa novas chamadas e mantém o caso como descritivo. Os valores dos testes de supervisão são sintéticos. [Modelo publicado pela Anthropic](https://platform.claude.com/docs/en/models/sonnet-5-5/overview) · [Sandbox do Claude Code](https://code.claude.com/docs/en/sandboxing)

## Resultados experimentais disponíveis

| Braço | Qualidade CA1–CA5 e CI | Consumo | Intervenções e tempos |
|---|---|---|---|
| A1 · Nativo | Pendente, sem entrega e sem CI do laboratório | Não medido | Não medidos |
| B1 · Fábrica | Pendente, sem entrega e sem CI do laboratório | Não medido | Não medidos |

Não há par elegível nem delta experimental. Os testes da árvore inicial e os testes sintéticos do supervisor são evidência de preflight. O MVP e os projetos existentes foram preservados. A publicação contém apenas os registros sanitizados. Os repositórios privados da execução serão preparados após a confirmação das condições pendentes.

## Consumo do preflight

A diferença entre snapshots nativos do Codex de 06:02:56 e 06:06:10, horário de São Paulo, registrou 2.327.564 tokens de entrada, dos quais 2.300.032 em cache, e 7.896 de saída, dos quais 3.777 de raciocínio. O intervalo cobre a maior parte da inspeção, antes da documentação e publicação. Esse consumo pertence à sessão de preparação.
