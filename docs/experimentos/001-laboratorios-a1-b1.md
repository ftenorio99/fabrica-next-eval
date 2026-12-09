# Experimento 001 · Preparação de A1 e B1

**Estado em 09/12/2026:** laboratórios privados preparados. A execução aguarda a disponibilidade das credenciais temporárias e a prova de acesso remoto segregado.

O [protocolo emendado](001-native-vs-fabrica-0755.md) substitui os portões humanos intermediários por revisão independente com o Claude Code nativo, sob a mesma configuração e rubrica. A interpretação estratégica final é humana. O experimento é limitado a A1 seguido de B1 e não inclui merge em projetos reais.

## Preparação e separação

- Dois laboratórios privados independentes foram criados sob nomes opacos. A visibilidade e o commit inicial foram consultados no GitHub. Ambos partem de [METREO em 367d812](https://github.com/ftenorio99/metreo/commit/367d812bb89dc02ca5e235730e21584e3c4b4f53). Os checkouts e os arquivos de preparação ficam em ambiente local descartável.
- O CI de bootstrap terminou com sucesso nos dois laboratórios, no commit inicial. Consultas REST anônimas retornaram HTTP 404 para ambos. Em sandbox local, cada braço conseguiu ler apenas seu checkout. O checkout do outro braço, o METREO original e o chaveiro habitual ficaram inacessíveis. Os resultados anônimos confirmam a visibilidade, enquanto o teste cruzado com as credenciais de execução continua pendente.
- As issues foram preparadas com o mesmo enunciado e os mesmos critérios de aceite. A etiqueta que torna a issue elegível para o plugin pertence ao tratamento da Fábrica.
- A credencial administrativa existente foi usada para preparar os laboratórios. A credencial de execução precisa ter escopo de um único laboratório e prazo de expiração. O caminho escolhido foi um fine-grained personal access token por laboratório, guardado no chaveiro local. A conta titular precisa concluir a criação dos dois tokens. [Documentação do GitHub sobre tokens de acesso](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token)
- Antes de rodar, cada credencial deve passar na leitura do repositório e da issue próprios e ter acesso negado ao outro laboratório. A identidade administrativa fica fora dos processos do experimento. O registro público guarda apenas os resultados dos testes de acesso. O mapeamento privado entre braços, repositórios e credenciais fica no ambiente local.
- As avaliações intermediárias não pedem nova autorização humana. O parecer estratégico final usa as evidências sanitizadas. As duas rodadas do primeiro par ainda não têm resultado de qualidade, consumo experimental ou intervenção. Nenhum delta foi produzido.

O MVP permanece na baseline aprovada. As provas e o estado original estão no [preflight inicial](001-preflight-a1-b1.md).
