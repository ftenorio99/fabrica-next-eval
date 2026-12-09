# Diagnóstico do Experimento Zero

Registro consolidado do diagnóstico de 9 de dezembro de 2026. O objetivo era avaliar a viabilidade de um laboratório independente para medir o ciclo de engenharia, incluindo o custo incremental da Fábrica Next frente aos harnesses nativos. A inspeção original foi somente leitura, exceto por uma prova de escrita em diretório temporário. Nenhum benchmark ou chamada de inferência foi executado para produzir o diagnóstico.

## Capacidades verificadas

| Capacidade | Evidência | Limite |
|---|---|---|
| Filesystem e terminal | Ubuntu 26.04.1 LTS, kernel 7.0.0-44-generic x86_64 e Bash 5.3.9. Leitura de repositórios e de arquivos locais de sessão. Escrita efêmera e remoção em diretório temporário. | O sandbox daquele momento bloqueou escrita em diretórios de estado de harnesses. |
| Git | Git 2.53.0 consultou branches, status, worktrees, commits e manifestos. | A inspeção não atualizou referências locais. |
| GitHub | O conector autenticado leu os manifestos nos commits de referência. A CLI `gh` 2.106.0 executou, mas a consulta de terminal falhou no ambiente do diagnóstico. | O acesso remoto daquela etapa foi comprovado pelo conector. A publicação posterior usou a CLI autenticada em outro perfil de permissões. |
| WSL | Kernel Ubuntu genérico. Sem marcadores de interoperabilidade, variáveis WSL, montagem de Windows ou executável WSL disponíveis. | O resultado descreve o ambiente acessado. |
| Codex | CLI 0.174.0. O Desktop listou sessões e retornou um turno anterior. | A CLI reportou uma restrição ao criar aliases no sandbox. |
| Claude Code | CLI 2.1.340. | A checagem de versão não exercitou autenticação ou inferência. |
| OpenCode | CLI 2.4.4 com XDG temporário. | O log no diretório habitual ficou inacessível para escrita pelo sandbox. |
| Antigravity | CLI 1.5.27 em diretório temporário. | A checagem de versão não exercitou inferência. |

## Projetos e disponibilidade de transcripts

| Projeto | Referências locais observadas | Referência pública verificada na etapa |
|---|---|---|
| Fábrica | Checkout em `7d28c7c`, versão 0.63.0, com um arquivo não rastreado preexistente. Worktree candidata em `f299617`, versão 0.75.3. Referência remota local em `c34cba2`, versão 0.75.4. Registro de instalação do Claude Code indicava 0.75.5. | [Fábrica 0.75.5 em e6766dc](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/.claude-plugin/plugin.json) |
| METREO | Checkout limpo em `367d812`, versão 0.1.0. | [METREO 0.1.0 em 0a01b60](https://github.com/ftenorio99/metreo/blob/0a01b60a4cc6dadf646eb9b9a5e212c72bfe3a1f/pyproject.toml) |

| Fonte local | Fábrica | METREO |
|---|---:|---:|
| Codex, JSONL e compactados | 61 arquivos até 06/12 | Nenhum associado na amostra |
| Claude Code, JSONL com eventos de conversa | 225 arquivos até 07/12 | 7 arquivos até 08/12 |
| OpenCode, SQLite | 30 sessões com mensagens até 04/12 | 1 sessão com mensagens em 08/12 |
| Antigravity, índice e bancos de conversas | 97 associações com arquivo até 08/12 | 15 associações com arquivo até 08/12 |

As unidades diferem entre fontes. Uma conversa do Antigravity pode estar associada a mais de um projeto. Contar arquivos e testar leitura de metadados não verifica completude, qualidade ou consumo de franquia.

## Decisões

- Comparar a mesma tarefa, commit inicial, configuração e modelo nos dois braços. Usar a Fábrica 0.75.5 no tratamento e registrar o commit efetivo da instalação.
- Avaliar triagem, spec, implementação e revisão com a mesma rubrica externa. Registrar critérios de aceite, CI, retrabalho, intervenções, tempo ativo, espera e uso observado.
- Usar o histórico para selecionar casos e validar a coleta. Reservar inferências sobre custo-benefício para execuções pareadas.
- Preservar transcripts e mapeamentos de identidade localmente. As evidências públicas são agregados, fixtures sintéticas e referências públicas que permitem verificar os artefatos versionados.
