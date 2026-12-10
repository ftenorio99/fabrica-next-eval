# Fábrica Next Eval

CLI local para atribuir o consumo registrado no Claude Code a etapas de engenharia e comparar execuções já realizadas. A comparação traz consumo, critérios de aceite, CI e intervenções humanas.

## Evidências versionadas

- [Diagnóstico do Experimento Zero](docs/experimento-zero/diagnostico.md)
- [Auditoria retrospectiva do Opus 5.5 High](docs/experimento-zero/auditoria-opus.md)
- [Revisões, validação e consumo da baseline](docs/experimento-zero/revisoes-e-validacao.md)
- [Consolidação e auditoria pré-publicação](docs/experimento-zero/publicacao.md)
- [Protocolo do Experimento 001](docs/experimentos/001-native-vs-fabrica-0755.md)
- [Auditoria do piloto A1 → B1](docs/experimentos/001-auditoria-retrospectiva.md)
- [Radar de Oportunidades](docs/radar-de-oportunidades.md)

Cada etapa concluída recebe um registro público vinculado ao commit. Os artefatos privados ficam fora do histórico Git.

## Uso

Execute da raiz do projeto com Python 3.11 ou superior. A implementação usa apenas a biblioteca padrão e foi validada com Python 3.14.4.

```bash
python3 -m fabrica_next_eval relatar /caminho/sessao.jsonl
```

O comando lê o arquivo principal e descobre os arquivos `<sessao>/subagents/agent-*.jsonl` na estrutura nativa do Claude Code. O relatório JSON vai para a saída padrão.

O [pré-teste com as fixtures](#pré-teste-local) mostra como gerar dois relatórios e compará-los a partir da raiz do projeto.

A ficha de cada execução declara `arm` (`native` ou `fabrica`), `task`, `initial_commit` (SHA completo), `harness` (`claude-code`), `harness_version`, `environment` (rótulo da configuração relevante), `model` e `effort`. Os resultados são declarados em `criteria` por identificador do critério, `ci` (`pass`, `fail` ou `pending`) e `interventions` (inteiro não negativo). Use identificadores sem dados sensíveis. Os [exemplos de ficha](tests/fixtures/native-run.json) mostram o formato.

A comparação calcula candidato menos baseline. Ela cruza modelo, esforço, versão do harness e sinais de uso da Fábrica com as fichas. `condition_evidence` indica quais condições foram observadas, parcialmente observadas, declaradas, divergentes ou estão ausentes. Os resultados dos critérios, do CI e das intervenções vêm das fichas, preenchidas com evidência externa ao CLI.

Exportações da mesma sessão são sinalizadas mesmo quando o arquivo mudou. Nesse caso os deltas ficam indisponíveis. O mesmo vale para deltas de consumo quando falta um subagente esperado. Deltas de outros pares incompatíveis, quando calculáveis, são descritivos. Ausência de resultado aparece como `null` ou `pending`.

O relatório usa o esquema 2. Gere novamente os relatórios do esquema 1 com `relatar` para recuperar a evidência necessária à comparação.

## Etapas externas

Use `relatar TRANSCRIPT --etapas ARQUIVO.json` para complementar a atribuição
de respostas sem etapa nativa. O arquivo é um registro local e privado.
`source_hashes` é um objeto com todos os nomes e SHA-256 de `sources` do
relatório original. `assignments` é uma lista de objetos com `message_id` e
`stage`. Use os rótulos `triagem`, `spec`, `implementar`, `revisar`,
`avancar`, `status`, `metricas` ou `setup`.

A seção `external_stage_attribution` mostra quantos IDs foram aplicados
(`applied`), quantos ficaram sem identificação inequívoca (`unresolved`) e
quantos foram ignorados por existir uma etapa nativa ou um conflito de etapa
(`ignored_native_stage`). Os agregados em `stages` seguem a regra de cobertura
das demais métricas. Uma referência de requisição pode aparecer em chamadas
distintas, como na fixture nativa. O leitor usa a referência para resolver
um ID de requisição ausente e usa o ID explícito quando disponível.
As etiquetas são declaradas pelo operador. Os totais,
as partições nativas e o resultado do comparador preservam a mesma semântica.
IDs e caminhos do registro ficam fora da saída.

Exemplo a partir da raiz, com uma fixture e seu ID sintético:

```bash
python3 - <<'PYTHON'
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

command = [sys.executable, "-m", "fabrica_next_eval", "relatar", "tests/fixtures/native.jsonl"]
report = json.loads(subprocess.check_output(command))
record = {
    "source_hashes": {row["source"]: row["sha256"] for row in report["sources"]},
    "assignments": [{"message_id": "native-2", "stage": "revisar"}],
}
with TemporaryDirectory() as directory:
    path = Path(directory) / "etapas.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    subprocess.run([*command, "--etapas", path], check=True)
PYTHON
```

## Decisões e limites

- A unidade de consumo é a resposta nativa. Fragmentos com o mesmo `message.id` são agrupados, inclusive entre arquivos. Quando o ID falta, `requestId` ou `requestRef` só associam o fragmento onde a relação é inequívoca. Respostas sem identidade segura ficam registradas no diagnóstico. Entradas incompatíveis para uma mesma resposta deixam o uso desconhecido. Para saídas cumulativas de fragmentos, usa-se o maior contador registrado.
- Modelo, esforço e versão vêm dos eventos do assistente, com preferência por `perTurnEffort` para o esforço. A etapa vem de `attributionSkill` e a origem de `requestRef` ligado a `api-request.querySource`. Uma origem nativa inequívoca prevalece mesmo quando um fragmento aparece espelhado. A localização no diretório de subagentes fornece uma origem genérica quando esse vínculo falta. Atividades sem atribuição ficam visíveis.
- Tokens de entrada, gravação no cache, leitura do cache e saída são grandezas separadas. `thinking_tokens` é parte da saída e aparece como detalhamento quando disponível. Cada subtotal registra quantas respostas forneceram o campo. Lacunas suprimem os deltas afetados. Os números representam o uso visível nos arquivos fornecidos. Chamadas internas ausentes do transcript, franquia e faturamento ficam sem estimativa.
- A saída inclui rótulos normalizados, nomes de fonte locais ao relatório, hashes SHA-256 dos arquivos, referências de linha e uma impressão digital do identificador da sessão. A impressão digital permite correlacionar relatórios da mesma sessão sem emitir o identificador original. Transcripts, IDs nativos, caminhos, prompts, comandos e resultados brutos ficam fora da saída. Uma repetição Bash indica comando, diretório e resultado iguais, com utilidade a avaliar.
- O leitor associa filhos à mesma sessão principal. Retornos nativos de `Agent` ou `Task` com `agentId` permitem identificar arquivos esperados. Ausência de respostas atribuíveis no arquivo esperado, uma chamada sem retorno identificável e um retorno sem chamada correspondente comprometem a cobertura. Eventos relevantes de outra sessão e linhas inválidas também são diagnosticados. Chamadas inteiramente ausentes do registro continuam fora do alcance da verificação.
- O leitor parte da evidência nativa, seguindo a abordagem do script histórico `stage-usage.py` da Fábrica. A atribuição por etapa e a comparação são a camada do Eval. Franquia e sua procedência ficam no METREO. O MVP não instala coletores nem cria uma integração com o METREO.

## Validação

### Pré-teste local

Execute este bloco em Bash a partir da raiz do projeto. Ele gera os relatórios em um diretório temporário, executa a comparação e verifica os resultados conhecidos do par. As fichas usam resultados de CI sintéticos. A execução verifica o CLI local e usa somente os arquivos versionados.

```bash
python3 - <<'PYTHON'
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

cli = [sys.executable, "-m", "fabrica_next_eval"]
fixtures = Path("tests/fixtures")
with TemporaryDirectory() as directory:
    native, fabrica = (Path(directory) / name for name in ("native.json", "fabrica.json"))
    for name, path in (("native", native), ("fabrica", fabrica)):
        with path.open("wb") as report:
            subprocess.run([*cli, "relatar", fixtures / f"{name}.jsonl"],
                           stdout=report, check=True)
    comparison = json.loads(subprocess.check_output([
        *cli, "comparar", native, fixtures / "native-run.json",
        fabrica, fixtures / "fabrica-run.json",
    ]))

calls = comparison["totals"]["calls"]
output = comparison["totals"]["tokens"]["output_tokens"]
if (comparison["comparable_conditions"], calls["baseline"], calls["candidate"],
        output["delta"]) != (True, 2, 3, 7):
    raise SystemExit("O par de fixtures divergiu do resultado esperado.")
print("Pré-teste OK: par comparável, 2 e 3 respostas, +7 tokens de saída.")
PYTHON
```

### CI no GitHub

O job **Validar CLI** executa a suíte, a compilação e o pré-teste local em
cada push. Na conferência de integração, use o resultado do job associado
ao SHA atual da branch candidata e confira se a base está incluída nesse
commit.

### Suíte

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q fabrica_next_eval tests
python3 tests/verify_metreo6.py /caminho/sessao-metreo-6.jsonl
```

As fixtures são sintéticas e incluem par de execuções, subagente, fragmentos cumulativos e marcadores de privacidade. No par sintético, a saída passa de 13 para 20 tokens, a diferença em cache lido é +2 e a diferença de raciocínio fica desconhecida. As regressões da revisão cobrem subagente esperado ausente ou vazio, nova exportação da mesma sessão, contradições entre a ficha e o transcript e o espelhamento de uma resposta principal em arquivo de subagente.

O verificador do METREO #6 requer a cópia nativa local, com os quatro arquivos de subagentes ao lado. Os resultados esperados vêm da auditoria retrospectiva que antecedeu a implementação.

| Medida no METREO #6 | Resultado |
|---|---:|
| Respostas distintas Opus 5.5 High | 262 |
| Fragmentos duplicados removidos | 263 |
| Entrada sem cache | 566 |
| Gravação em cache | 1.674.663 |
| Leitura de cache | 42.469.472 |
| Saída | 424.768 |
| Respostas dos quatro subagentes de revisão | 92 |
| Saída dos revisores | 132.808 |

Na validação local, o CLI processou os cinco arquivos em aproximadamente 0,16 s de tempo decorrido. Uma execução das oito verificações sintéticas levou aproximadamente 0,15 s. Nenhuma delas iniciou inferência.

## Recursos do desenvolvimento

Contadores cumulativos nativos do Codex, medidos pela diferença entre os snapshots de **05:33:19** e **05:38:54** (São Paulo, 09/12/2026). O intervalo cobre a implementação e a maior parte da validação. Ele se encerra antes deste registro final.

| Contador do Codex | Diferença no intervalo |
|---|---:|
| Entrada total | 1.027.411 tokens |
| Entrada atendida por cache, dentro da entrada total | 1.011.840 tokens |
| Saída total | 15.913 tokens |
| Raciocínio, dentro da saída | 2.767 tokens |

São contadores de contexto e geração acumulados na sessão de desenvolvimento. Tempo ativo humano, franquia marginal e faturamento não foram medidos.

### Correções e nova revisão independente

Em 09/12/2026, os 14 testes de regressão passaram. O relatório histórico completo do METREO #6 preservou os totais da tabela. Uma leitura isolada do arquivo principal registrou 170 respostas e 291.960 tokens de saída, com quatro subagentes esperados ausentes.

A nova revisão independente confirmou as quatro correções e reproduziu cinco variações de fontes ausentes ou vínculos inconclusivos. O revisor considerou o MVP apto no escopo aprovado. A completude de um arquivo cortado sem sinal de truncagem continua indeterminada.

| Contador nativo do Codex | Implementação e validação, 05:43:29–05:49:03 | Revisão independente, 05:47:01–05:48:36 |
|---|---:|---:|
| Entrada total | 1.971.060 | 1.638.904 |
| Entrada em cache, incluída na entrada total | 1.959.296 | 1.623.040 |
| Saída total | 11.812 | 3.005 |
| Raciocínio, incluído na saída | 2.519 | 1.028 |

Horários de São Paulo. A primeira coluna de métricas é a diferença entre dois snapshots da sessão principal. A segunda vem do contador isolado do revisor, que inclui contexto herdado. Os snapshots antecedem o encerramento das respectivas sessões.
