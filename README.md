# EsteiraVideo — Manual Operacional da Agência Multi-Agente (Estações 0 a 4)

Arquitetura reutilizável para operar uma agência completa de criação de conteúdo animado 3D, engenharia web, distribuição multicanal e monetização usando agentes especializados em janelas de contexto isoladas.

> **Como usar este README no dia a dia:** consulte o **[Guia de Comandos `/`](#3-guia-completo-de-comandos--por-estação)** para saber qual comando enviar em qual chat, a **[Jornada de 1 Episódio](#4-jornada-ponta-a-ponta-de-1-episódio)** para localizar em que etapa você está, e o **[Glossário](#2-glossário-oficial-da-esteira)** sempre que aparecer uma sigla (`ADR`, `HO`, `Gate`, `EXP`, `DLP`).

---

## 1. Arquitetura da Agência (Visão em 10 Segundos)

```mermaid
flowchart TD
    E0["Estação 0 — Agente Orquestrador<br/>/orquestrador • /sincronizar-chats • /revisao-externa • /publicar-esteira"]
    C["/cardapio — Catálogo Dinâmico de Skills<br/>docs/cardapio_skills.json"]
    B["Segundo Cérebro (3 Camadas)<br/>MAPA_CEREBRO.md • APRENDIZADOS.md • DECISOES_ADR.md • EXPERIMENTOS.tsv • handoffs.jsonl • Graphify"]

    E1["Estação 1 — Produção Audiovisual<br/>/nova-saga • /novo-episodio • /produzir-ep • /status-producao"]
    E2["Estação 2 — Engenharia Web & Infra<br/>/status-site • /site-deploy"]
    E3["Estação 3 — Distribuição & Redes<br/>/status-rotina • /distribuir"]
    E4["Estação 4 — Negócios & Monetização<br/>/status-negocios • /monetizar"]

    E0 <--> B
    E0 --> C
    E0 --> E1 & E2 & E3 & E4
    E1 -->|Episódio 16:9 + Cortes 9:16 + .srt + Thumb| E3
    E3 -->|Links públicos no CATALOGO.md| E2
    E3 -->|Métricas diárias CSV + Comentários| E4
    E4 -->|Planos de produtos / CTAs| E1 & E2 & E3
```

> **Mapa Interativo Detalhado (Archify):** abra `docs/arquitetura_agencia.html` no navegador para explorar nós, fronteiras de segurança e fluxos com zoom, busca e exportação SVG/PNG.

---

## 2. Glossário Oficial da Esteira

| Termo / Sigla | O que significa | Onde fica | Para que serve na prática |
| :--- | :--- | :--- | :--- |
| **`ADR`** (*Architecture Decision Record*) | Registro de Decisão Arquitetural (`ADR-001`, `ADR-002`...) | `docs/DECISOES_ADR.md` | Documenta **o que decidimos, por quê e o que rejeitamos**. Evita que novos chats repitam debates já resolvidos ou desfaçam regras importantes. |
| **`HO`** (*Hand-off*) | Ordem de serviço / passagem de bastão entre Estações (`HO-001`...) | `docs/handoffs.jsonl` | Permite enviar apenas 1 linha no outro chat (`Execute o HO-007`) enquanto o agente lê o escopo completo, prazo e arquivos de referência no JSONL. |
| **`Gate 1 / 2 / 3`** | Portões obrigatórios de aprovação humana na produção de vídeo | `<ep>/estado.json` | **Gate 1:** aprova roteiro/storyboard antes de gerar mídia. **Gate 2:** aprova keyframes, áudios e prompts antes de gerar vídeo. **Gate 3:** aprova o episódio montado e auditado antes da distribuição. |
| **`EXP`** (*Experimento*) | Teste controlado de hipótese (padrão Karpathy) | `estrategia/EXPERIMENTOS.tsv` | Registra hipótese, métrica-alvo, baseline, resultado real e veredito (`MANTER`, `DESCARTAR` ou `EM_TESTE`) para evoluir a agência por dados, não por achismo. |
| **`Ledger`** | Diário numérico de custo e esforço por episódio | `estrategia/LEDGER_PRODUCAO.tsv` | Mede horas humanas, créditos gastos, refações de imagem/clipe, erros de QA e duração final por episódio. |
| **Segundo Cérebro (3 Camadas)** | Memória organizada para economizar tokens | `docs/MAPA_CEREBRO.md` + `docs/` + `graphify-out/` | **Camada 1:** índice fino (`<120` linhas). **Camada 2:** aprendizados, ADRs, experimentos e hand-offs. **Camada 3:** grafo estrutural local (`graphify`, custo `$0` de API). |
| **Motor vs. Instância** | Separação entre template genérico e estúdio real | Repo `EsteiraVideo` vs. workspace local | O **Motor** (este repo) guarda apenas regras, skills e templates reutilizáveis; a **Instância** guarda sua marca, episódios, métricas e segredos locais. |
| **`Single-Writer`** | Regra de dono único por arquivo | `AGENTS.md` | Apenas 1 Estação edita cada arquivo crítico (ex.: Estação 1 edita `estado.json` 1–9; Estação 2 edita `site/*`; Estação 3 edita `lancamento/*`), evitando sobrescrita acidental. |
| **`DLP` & Lista Branca** | *Data Loss Prevention* (prevenção de vazamento) | `scripts/publicar_motor.py` | Exporta somente arquivos autorizados e bloqueia o `push` se detectar qualquer API key, token, senha, IP ou termo privado da instância. |
| **`Estratégia B` (`D0 / D+1 / D+2`)** | Cadência de lançamento multicanal | `lancamento/agenda_distribuicao.md` | Publica o Episódio `16:9` primeiro (`D0`), o Short aventura no dia seguinte (`D+1`) e o Reel família em `D+2` (`+2h` no Instagram), permitindo vincular *Vídeo relacionado* desde o minuto 0. |
| **Anti-Pop-in, Anti-Morphing & Anti-Eco** | Travas de consistência visual e vocal em vídeo IA | `novel-series-studio` + `produzir-ep` + `scripts/validar_prompts_video.py` | Impede figurantes minúsculos (`<6%`), bloqueia re-descrição de cenário, homógrafos PT-BR e eco via linter automático (`validar_prompts_video.py`), exige 1 chat novo por clipe no Gemini Web e valida via OpenCV (`diff_f0 <= 25`, `diff_bg <= 6`). |
| **Zero Boca Muda & Verbatim** | Padrão de qualidade para cortes `9:16` | `novel-series-studio` | Teasers com narração em off usam só planos sem personagens mexendo a boca e legendas 100% palavra por palavra com caixa escura. |
| **Anti-Drift & Cinturão Anti-Desperdício (`-c:v copy`)** | Correção cirúrgica de áudio e borda sem regerar vídeo | `novel-series-studio` | Corrige timbre/fala isolada lendo `[0:a]` direto do MP4 com `aresample=async=1:first_pts=0`, remove gagueira substituindo só a sílaba no áudio (`-c:v copy`, crossfade `15–25 ms`, sem cortar frames) e limpa pop-in lateral estático com máscara Gaussiana OpenCV do frame `0.0s` (`-c:a copy`, `0` créditos). |
| **Esteira Matt Pocock** | Fluxo disciplinado de engenharia de software (Site) | `site-deploy` | Sequência obrigatória: `grill-me → to-spec → to-tickets → implement/tdd → code-review → merge aprovado`. |
| **`/cardapio`** | Catálogo dinâmico de skills sob demanda | `docs/cardapio_skills.json` | Lista skills `core`, `recomendada` e `opcional` por Estação sem obrigar instalar tudo antecipadamente. |

---

## 3. Guia Completo de Comandos `/` por Estação

> **Regra de Ouro:** execute cada Estação em **uma conversa dedicada** (nunca misture governança, produção de vídeo, código do site, redes sociais e monetização no mesmo chat).

### Estação 0 — Agente Orquestrador *(Governança, Memória & Arquitetura)*
| Comando | O que faz | Quando usar | O que entrega |
| :--- | :--- | :--- | :--- |
| **`/orquestrador`** | Audita o Segundo Cérebro, checa saúde das Estações 1–4 e aponta gargalos/hand-offs abertos | Início da semana ou quando quiser visão executiva da agência | Painel BLUF das 5 Estações + 3 ações de maior alavancagem |
| **`/sincronizar-chats`** | Roda `validar_estado.py` + `coletar_chats.py`, lê `handoffs.jsonl` e o delta dos chats das Estações 1–4 | Após concluir um episódio, lote de distribuição ou ajuste importante | Consolidação de aprendizados em `docs/APRENDIZADOS.md`, detecção de desvios e cursor atualizado |
| **`/revisao-externa`** | **Modo A:** gera dossiê Red Team sanitizado para outra IA (Claude/Muse/GPT). **Modo B:** faz curadoria crítica do parecer retornado | A cada marco importante ou quando trouxer relatório de auditor externo | Prompt sanitizado (Modo A) ou tabela `ADOTAR / ADAPTAR / REJEITAR` + novo `ADR` (Modo B) |
| **`/publicar-esteira`** | Exporta a Lista Branca do Motor, executa Scanner DLP e exibe `git diff` antes de publicar | Quando uma melhoria validada na instância merecer ir para o repo template | Release limpo no GitHub com `0` vazamentos (após sua aprovação) |
| **`/cardapio`** | Mostra skills instaladas e opcionais sob demanda *(funciona em qualquer Estação 0–4)* | Quando precisar de uma capacidade nova sem poluir o contexto | Tabela por tier (`core` / `recomendada` / `opcional`) com recomendação |

### Estação 1 — Agente de Produção Audiovisual *(Roteiro, 3D, Vídeo, QA & Teasers)*
| Comando | O que faz | Quando usar | O que entrega |
| :--- | :--- | :--- | :--- |
| **`/status-producao`** | Lê `CATALOGO.md` e todos os `estado.json` ativos e confere arquivos reais nas pastas de entrega | Para saber exatamente em qual etapa cada episódio está parado | Tabela BLUF por episódio + próximo comando exato |
| **`/nova-saga`** | Faz ideação socrática (`grill-me`), cria pastas e gera a Bíblia imutável de uma nova série | Apenas ao iniciar uma nova saga/temporada | `sagas/sagaXX/biblia.md` + registro em `docs/CATALOGO.md` |
| **`/novo-episodio`** | Cria pastas do episódio, inicializa `estado.json` e gera roteiro + storyboard blindado (Cadeia Causal Única + continuidade) | Ao começar um novo episódio (`Etapas 01–02`) | `estado.json` + `storyboard_<slug>.md` pronto para **Gate 1** |
| **`/produzir-ep`** | Lê `estado.json` e executa **apenas a próxima etapa pendente** (`03` Keyframes → `04` TTS → `05` Gate 2 → `06` Clipes Neon Alto/Flow + Anti-Morphing → `07` Montagem OpenCV + End Card + `.srt` → `08` QA Duplo Gate 3 → `09` Cortes `9:16` + Thumb) | Em cada avanço da produção até fechar o episódio | Entregáveis auditados da etapa + `estado.json` e `LEDGER_PRODUCAO.tsv` atualizados |

### Estação 2 — Agente de Engenharia Web & Infra *(Site, SEO Técnico & VPS)*
| Comando | O que faz | Quando usar | O que entrega |
| :--- | :--- | :--- | :--- |
| **`/status-site`** | Audita site ao vivo (`HTTP 200`), saúde do container Docker na VPS, Git local e compara `CATALOGO.md` × site publicado | Antes de atualizar o site ou na revisão semanal | Painel BLUF com divergências Catálogo → Site |
| **`/site-deploy`** | Atualiza, testa e publica o site seguindo obrigatoriamente a **esteira Matt Pocock** (`grill-me → spec → tickets → TDD → code-review → merge aprovado → deploy sem root via web.vps_deploy_script`) | Em lote semanal pós-estreias ou ao evoluir páginas do site | Branch testada, merge aprovado no GitHub e produção validada (`HTTP 200`) |

### Estação 3 — Agente de Distribuição & Redes *(YouTube, Instagram, Cron VPS & Comentários)*
| Comando | O que faz | Quando usar | O que entrega |
| :--- | :--- | :--- | :--- |
| **`/status-rotina`** | Audita YouTube (API v3) + cron Instagram na VPS, coleta métricas diárias (`metricas_diarias.csv`), confere comentários pendentes e roda pós-estreia em lote no YouTube Studio (*Vídeo relacionado* + comentário fixado) | Pós-estreias em lote ou conferência de agenda/métricas | Painel BLUF de publicados, agendados e pendências executadas + `CATALOGO.md` atualizado |
| **`/distribuir`** | Roda `validar_estado.py` + Gate `Metadados × Vídeo Final`, agenda episódio `16:9` + `.srt` pt-BR + Shorts no YouTube (`publicar_youtube.py`), agenda Reels na VPS (`publicar_instagram.py`) no funil de 1 destino único e gerencia triagem de comentários (`gerenciar_comentarios.py`) | Quando a Estação 1 entregar um episódio fechado (via `HO-XXX`) | Publicações agendadas com idempotência + `estado.json` etapa 10 e `CATALOGO.md` atualizados |

### Estação 4 — Agente de Negócios & Monetização *(Receita Ética & Experimentos)*
| Comando | O que faz | Quando usar | O que entrega |
| :--- | :--- | :--- | :--- |
| **`/status-negocios`** | Cruza `CATALOGO.md`, `metricas_diarias.csv`, `EXPERIMENTOS.tsv` e `MONETIZACAO.md` nas 5 camadas de receita | Revisão quinzenal ou mensal (cadência enxuta) | Painel BLUF por camada separando fato real de `[HIPÓTESE]` |
| **`/monetizar`** | Especifica produtos digitais, funis (Livro, Kits Pedagógicos, Clube, Parcerias), metas YPP e hipóteses testáveis | Ao planejar ou evoluir uma frente comercial | Plano em `estrategia/` + hand-offs para Estações 1, 2 ou 3 |

---

## 4. Jornada Ponta a Ponta de 1 Episódio (Onde Cada Etapa Acontece)

| Fase | Estação | Comando / Ação | O que acontece | Portão / Controle |
| :-: | :--- | :--- | :--- | :--- |
| **0** | Estação 0 | Criar cadeia `HO` | Orquestrador gera 3 hand-offs encadeados (`Produção → Distribuição → Site`) | `validar_estado.py` (`0` erros) |
| **1–2** | Estação 1 | `/novo-episodio` | Scaffold, `estado.json`, roteiro enxuto, Cadeia Causal Única e storyboard | **Gate 1** (aprovação humana) |
| **3–5** | Estação 1 | `/produzir-ep` | 10 Keyframes 3D + Folha de Contato (Anti-Pop-in) + Áudios TTS + Prompts V2 validados por `validar_prompts_video.py` | **Gate 2** (aprovação humana) |
| **6** | Estação 1 | `/produzir-ep` | Geração de clipes (**1 chat novo/clipe no Gemini Web Neon Alto** / Flow fallback) + OpenCV `diff_f0<=25` + auditoria 4 eixos | Aprovação de clipes |
| **7–8** | Estação 1 | `/produzir-ep` | Montagem OpenCV sub-pixel + HyperFrames (`-c copy`) + End Card (`?`) + `.srt` manual + QA Duplo | **Gate 3** (aprovação humana) |
| **9** | Estação 1 | `/produzir-ep` | 2 cortes `9:16` Meta-safe (`yuv420p tv`, `<=3.8 Mbps`, `+faststart`, frame `0` iluminado) + Thumb `1280x720` + `LEDGER` | Fecha `HO` da Estação 1 |
| **10** | Estação 3 | `/distribuir` | Gate `Metadados × Vídeo`, upload YouTube + `.srt` `serving` + agendamento Estratégia B (`D0/D+1/D+2`) + VPS Reels | Fecha `HO` da Estação 3 |
| **11** | Estação 3 | `/status-rotina` | Pós-estreia no YouTube Studio (*Vídeo relacionado* + comentário fixado) + coleta de métricas + triagem diária de comentários (`agy` VPS) | Rotina contínua |
| **12** | Estação 2 | `/site-deploy` | Atualiza site em lote na esteira Matt Pocock + testes de contrato + deploy isolado VPS | Merge aprovado → Fecha `HO` Site |
| **13** | Estação 0 & 4 | `/sincronizar-chats` / `/status-negocios` | Consolida aprendizados, atualiza `EXPERIMENTOS.tsv` e avalia revisão externa (`/revisao-externa`) | Evolução contínua |

---

## 5. Comece em 10 Minutos (Monte sua Própria Instância)

1. Clone este repositório no seu workspace.
2. Copie `config/studio.example.json` para `config/studio.json` (já está no `.gitignore`) e preencha os parâmetros operacionais do seu estúdio.
   - **Segurança:** **nunca** coloque senhas, API keys, tokens OAuth ou chaves SSH em `config/studio.json`. Mantenha credenciais em arquivos locais gitignored (`chaves.env`, tokens OAuth, chave SSH).
3. Copie os templates de `docs/templates/` para `docs/` e `estrategia/`.
4. Instale a skill global de produção 3D copiando `skills-globais/novel-series-studio/` para a pasta de skills globais do seu agente.
5. Abra um chat dedicado por Estação (0 a 4) e comece rodando `/orquestrador` ou `/cardapio`.

---

## 6. Segurança & Exportação Limpa do Motor
- Toda publicação neste repositório passa por `scripts/publicar_motor.py`, que copia **somente arquivos da Lista Branca** e executa o **Scanner DLP** bloqueando automaticamente qualquer credencial, arquivo proibido ou termo privado da instância.
