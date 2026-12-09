# Experimento 001 · Claude Code nativo versus Fábrica Next 0.75.5

**Estado em 09/12/2026:** A1 → B1 encerrado como piloto operacional inelegível para inferência experimental. O segundo par permanece pendente e não foi iniciado. [Auditoria de encerramento](001-auditoria-retrospectiva.md). A baseline de medição é o [Fábrica Next Eval em 9f9e5c9](https://github.com/ftenorio99/fabrica-next-eval/commit/9f9e5c9d9fc3d0aaad4857dce80b7f7f999386b2).

## Escopo aprovado para a execução inicial

O estimando é o benefício incremental de ativar a Fábrica Next 0.75.5 no Claude Code sob portões metodológicos comuns aos dois braços. A comparação mantém triagem, aprovação da spec e veredito final como condições do estudo. Ela não estima a diferença integral entre engenharia nativa e a metodologia Fábrica.

A autorização atual limita a execução a **A1 → B1**, condicionada ao preflight. O segundo par descrito no desenho permanece reservado. Com um só par, resultados elegíveis são descritivos. A regra de confirmação em duas ordens e o limiar de 15% ficam pendentes. Deltas de pares incompatíveis ficam fora de conclusões experimentais.

[Resultado do preflight A1 → B1](001-preflight-a1-b1.md)

## Emenda aprovada aos portões de A1 e B1

Os dois braços passam pelos mesmos portões intermediários, operados por avaliadores independentes com o Claude Code nativo e a Fábrica desabilitada. Cada avaliação é somente leitura, com sessão nova, sem memória do autor ou do outro braço, na versão 2.1.340, modelo `claude-sonnet-5-5` e esforço `medium`. Cada avaliador recebe artefatos identificados por rótulos opacos. Registre qualquer evidência que revele o tratamento.

- **Portão da spec.** Aplique a mesma rubrica para verificar CA1–CA5, limites de escopo, preservação da coleta, cobertura de falhas e verificabilidade. Registre por critério `pass`, `fail` ou `pending`. A implementação só avança após parecer sem bloqueadores. No braço B, o operador registra esse parecer no portão do plugin como avaliação independente.
- **Portão do PR.** Aplique CA1–CA5, revisão do diff e verificação do CI ao commit entregue. A avaliação tem acesso somente à árvore final e às evidências funcionais necessárias. As decisões estratégicas finais permanecem humanas. O experimento termina com o parecer técnico e o PR aberto no laboratório privado.

O fluxo de entrega de cada braço permanece em uma sessão principal. Avaliações externas com a configuração comum têm sessões próprias, declaradas como tal. Registrar os tokens e o tempo de cada uma separadamente e incluí-los no controle dos limites do braço. O MVP compara apenas os dois relatórios de execução principal. O total por braço, quando houver cobertura verificável, soma separadamente a execução principal e as avaliações independentes. Se faltar cobertura em qualquer componente, o total do braço fica incompleto.

O operador verifica, antes da primeira inferência, que cada credencial temporária permite ver apenas seu laboratório entre os dois repositórios privados, que o checkout adversário não está montado e que o perfil do harness não compartilha memória. A mesma permissão nominal é aplicada aos dois braços. Os repositórios reais ficam fora do experimento.

[Registro de preparação dos laboratórios](001-laboratorios-a1-b1.md) · [Resultados sanitizados de A1 → B1](001-resultados-a1-b1.md)

## Demanda selecionada

**EXP-001 · Ler o último snapshot do Codex no METREO.** Acrescentar `metreo codex status --json` para o operador consultar o snapshot local já gravado por `collect`, inclusive quando estiver offline. A demanda é nova para este protocolo. Ela cruza CLI, persistência, atualidade, tratamento de falhas e privacidade. Tem critérios verificáveis com fixtures, sem credenciais e sem consultar provedores.

O código inicial é o [METREO em 367d812](https://github.com/ftenorio99/metreo/commit/367d812bb89dc02ca5e235730e21584e3c4b4f53). Nesse commit, `metreo codex` oferece `collect`, o formato do snapshot já existe e a atualidade é calculada na leitura. A demanda usa a mesma estrutura de armazenamento. Não inclui coletor novo, migração de dados ou interface gráfica.

**Enunciado idêntico nos dois braços.** Entregar o comando e seus testes, preservar `metreo codex collect` e usar estes critérios como fonte de aceite:

| Critério | Verificação independente |
|---|---|
| CA1 · Snapshot válido | Em estado XDG descartável, o comando sai com 0 e escreve um único objeto JSON em stdout. O objeto tem exatamente `state`, `last_attempt_at`, `last_success_at` e `metrics`. `state` reflete o status persistido. Datas são UTC no formato do snapshot ou `null`. Cada item de `metrics` contém exatamente `window`, `remaining_percent` e `freshness`. Valores ausentes ficam `null`. |
| CA2 · Atualidade e falha anterior | Com relógio fixado no teste, verificar pontos em 180 s e depois de 180 s, e um reset no instante da consulta. Verificar que uma última tentativa falha mantém o status de falha e as datas observadas. Reusar a política atual do Codex para `freshness`. |
| CA3 · Ausente e inválido | Sem arquivo, sair com 0 e retornar `state: "missing"`, datas nulas e lista vazia. Com JSON inválido, schema ou harness incompatível, ou erro de leitura, sair com 1, stdout vazio e mensagem fixa em stderr. Verificar que bytes do arquivo, identidades e caminhos privados não aparecem. |
| CA4 · Operação somente leitura | Verificar estado e bytes antes e depois, inclusive no diretório XDG inicialmente ausente. Um executável Codex de teste registra qualquer invocação. O comando não inicia coleta, rede ou subprocesso e não cria arquivos, locks ou diretórios. |
| CA5 · Regressões e entrega | `make lint` e `make test` verdes no commit final e no CI do laboratório. O diff inclui cobertura dos cenários e mantém o comportamento existente de `collect`. |

## Condições controladas

Em todos os braços, usar **Claude Code 2.1.340**, **`claude-sonnet-5-5`** e esforço **`medium`** como configuração inicial. Antes da execução futura, confirmar a disponibilidade dessa combinação e fixar o mesmo binário, modelo, esforço, SO, dependências do lockfile, configuração de permissões, política de rede, conta, tempo e ferramenta de revisão. Mudança necessária de versão ou modelo exige nova versão deste protocolo antes da primeira rodada. A seleção é uma decisão de orçamento e escopo. Seu desempenho ainda é desconhecido.

| Braço | Tratamento |
|---|---|
| A · Nativo | Claude Code com ferramentas e planejamento nativos. Plugin da Fábrica desabilitado. O operador oferece a mesma issue e os mesmos portões. O agente escolhe como triar, especificar, implementar e revisar com os recursos nativos disponíveis. |
| B · Fábrica | Mesmo Claude Code com a Fábrica ativada a partir do [commit e6766dc, versão 0.75.5](https://github.com/ftenorio99/fabrica/blob/e6766dc656f4f258a0f753a252573dd7e7d1b0cb/.claude-plugin/plugin.json). Usar as etapas da versão fixada, incluindo revisão. Fixar o tratamento na instalação, sem atualizar o plugin entre sessões. |

Preparar quatro ambientes descartáveis e independentes a partir do mesmo commit, com issues equivalentes, workflow de CI idêntico e nomes de execução opacos. Usar repositórios de laboratório privados para o trabalho de issue e PR. O METREO público serve de fonte da árvore inicial. Nenhuma execução publica código no METREO público.

O commit original inclui instruções de fluxo da Fábrica. Aplicar e registrar nos dois braços a mesma orientação inicial de que o protocolo define o fluxo deste estudo e que as demais convenções do projeto continuam válidas. Conferir que somente B carrega o plugin, as skills e os hooks do tratamento. Essa sobreposição de documentação é uma exposição comum e fica registrada como limitação. A árvore do projeto e o conjunto de ferramentas nativas permanecem iguais.

Executar em sessões novas e sem memória compartilhada. Usar dois pares em sequência, **A → B** e **B → A**, sem reutilizar branches, soluções ou resultados. O operador usa o mesmo texto de início e a mesma política de resposta a dúvidas. Falha de ambiente ou condição divergente permanece registrada, com o motivo de invalidação. Uma execução incompleta continua no relatório como resultado descritivo. Parar se o ambiente não puder ser mantido estável. Nenhuma rodada adicional será iniciada automaticamente.

As fronteiras comuns são **issue entregue → triagem e proposta de spec → aprovação humana da spec → implementação e verificações → revisão do agente → PR e CI → veredito humano**. As duas aprovações seguem a mesma rubrica. O veredito final encerra a medição, com o PR preservado para inspeção.

## Avaliação independente e regra de interpretação

Um avaliador separado recebe a árvore final, o diff e as evidências funcionais em ordem codificada. O material apresentado para pontuação não inclui nomes de braços, histórico dos agentes, etiquetas, commits de processo nem tokens. Quando os próprios artefatos revelarem o braço, registrar que o cegamento foi parcial. O avaliador usa testes com snapshots sintéticos sob XDG temporário, verifica CA1–CA5 e executa lint e teste no commit entregue. A ficha guarda `pass`, `fail` ou `pending` por critério e o resultado do CI.

A classificação por execução exige todos os critérios aprovados, CI verde e ausência de defeito bloqueante. Além dos critérios, registrar falhas por severidade, rodadas de revisão, quantidade de intervenções humanas, tempo ativo do agente e espera por pessoas ou CI. Uma intervenção é uma ação discricionária que redireciona ou desbloqueia o agente. Os dois portões planejados são contabilizados separadamente.

Relatar diferenças **B menos A** em cada par. Priorizar qualidade e conclusão dentro do limite. Se ambos passarem a rubrica, tratar um movimento de pelo menos 15% em tokens de saída ou tempo ativo, na mesma direção nos dois pares, como sinal operacional deste piloto. Um ganho em uma métrica acompanhado de piora em outra é um trade-off a relatar junto com as intervenções, a incerteza e a leitura e gravação de cache. O piloto mede uma tarefa e permite conclusões nesse recorte.

## Limites de consumo

| Medida | Por execução | Teto planejado para quatro execuções |
|---|---:|---:|
| Tempo ativo do agente | 45 min | 180 min |
| Tempo decorrido, incluindo espera | 120 min | 480 min |
| Tokens de saída | 40.000 | 160.000 |
| Tokens de entrada sem cache + gravação em cache | 400.000 | 1.600.000 |
| Tokens lidos de cache | 6.000.000 | 24.000.000 |
| Rodadas de correção após revisão | 1 | 4 |

Cronometrar por fase e conferir o consumo após cada transição ou, durante uma fase longa, a cada cinco minutos. Interromper no primeiro limite observado e registrar ponto de parada, valor medido e eventual excedente entre leituras. Os limites de tokens são operacionais, pois uma chamada em voo pode ultrapassar a marca. Sem telemetria suficiente para supervisionar o limite, pausar novas chamadas até restabelecer a medição. Nenhuma troca de modelo, repetição de execução ou retirada de outlier é automática. A leitura de franquia do METREO, se já disponível, fornece contexto da janela e fica separada da atribuição de tokens.

## Coleta, verificação e publicação

1. Antes de iniciar, versionar neste repositório um manifesto público com SHAs verificados, identificadores opacos, ordem, versões e condições invariantes. Guardar privadamente as associações com repositórios de laboratório, registros nativos e snapshots. Fixar a rubrica e as fixtures de aceite antes de ver qualquer solução.
2. Registrar início e fim de cada fase, espera, intervenções, tentativas de revisão, cabeçalho de configuração, commit entregue e CI. Preservar o JSONL principal e os subagentes com acesso restrito. Se uma execução exigir uma nova sessão, registrar a quebra de continuidade. O MVP compara dois relatórios de sessão e não consolida várias sessões de um braço. Nesse caso, publicar os resultados parciais por sessão e retirar o par da comparação primária. Registrar modelo ou esforço divergente e cobertura parcial como condições impeditivas.
3. Gerar localmente `relatar` em cada sessão e `comparar` em cada par, com as fichas de resultado. Verificar os diagnósticos e a evidência observada das condições. A Fábrica pode atribuir seus próprios marcadores de etapa. No braço nativo, registrar manualmente as fronteiras por eventos e horário e manter visível a ausência de atribuição automática. A comparação primária de tokens usa os totais. Qualquer cálculo por fase segue o mesmo procedimento manual nos dois braços e explicita lacunas.
4. Publicar apenas evidências revisadas de etapas concluídas, com uma referência ao commit da etapa. Incluir resultados por CA, CI, intervenções, tempos, totais por categoria, cobertura e justificativas. Manter privados os transcripts, prompts, saídas brutas, hashes e impressões digitais de sessão, credenciais, rotas privadas e mapeamentos. Usar fixtures sintéticas para demonstração pública. A revisão de privacidade abrange todo o conteúdo e histórico que será enviado.
