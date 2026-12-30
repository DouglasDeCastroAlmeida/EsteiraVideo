---
name: novel-series-studio
description: Esteira profissional de ponta a ponta para criar, editar, auditar, embalar e promover séries animadas narrativas / novelas educativas 3D (Storybook 3D / Novel Cinematográfico) com custo zero extra. Cobre Bíblia da Série (Soberania da Bíblia), roteiro e storyboard, keyframes, vozes Gemini TTS, clipes Google Flow (Veo), embalagem lossless HyperFrames + FFmpeg (-c copy), auditoria integral de elenco e vídeo (FFmpeg + Agentic Video Understanding), correção cirúrgica anti-drift e fábrica de Teasers/Shorts 9:16 para celular (PySceneDetect + Regra Zero Boca Muda + Legendas 100% Verbatim). Use sempre que o usuário quiser criar, continuar, revisar, embalar ou gerar teasers/shorts de episódios de uma série animada narrativa.
---

# Novel Series Studio — Produção de Séries Animadas Narrativas (Novela 3D)

Esteira completa e validada em produção real para transformar histórias/livros em **séries episódicas 3D calmas (*Tela Segura*)** com consistência rigorosa de visual, voz, sincronia e pacote de lançamento (`16:9` + Teasers/Shorts `9:16`), a **custo zero extra** (Google AI Pro + ferramentas locais gratuitas: Gemini API/TTS, Google Flow/Veo, HyperFrames, FFmpeg e PySceneDetect).

---

## 1. Guardrails Invioláveis (Ler Antes de Qualquer Ação)

1. **Soberania da Bíblia do Projeto (Fonte Única da Verdade):** Durante qualquer edição, correção ou novo episódio, **é proibido** alterar ou improvisar definições já travadas em `biblia_da_serie.md` (elenco de vozes por personagem, nomes, paleta, estilo visual e referências). Siga a Bíblia **à risca**. Se o criador decidir mudar algo, **atualize primeiro a Bíblia** e só depois execute.
2. **Regra Zero Remendo:** Nunca aplicar máscara congelada, crop exagerado ou corte no meio de falas sobre clipes 3D do Flow. Defeito de geração 3D/lip-sync só se corrige regerando a cena na origem (ou aceitando conscientemente).
3. **Regra Anti-Drift na Edição de Áudio:** Ao substituir trechos isolados de áudio em um vídeo pronto, **nunca** fatiar/concatenar a faixa principal nem passar por `.wav` intermediário para re-muxar. Ler `[0:a]` **diretamente do MP4** com `aresample=async=1:first_pts=0`, mutar apenas as janelas com `volume=0` (rampa `60–80ms`) e sobrepor com `adelay` + `amix`. Validar desvio `<= ±0.05s` no início, meio e fim.
4. **Auditoria Obrigatória Antes da Entrega:** Nunca entregar vídeo ou teaser sem validar previamente: decodificação integral FFmpeg (`0` erros), loudness (`LUFS`), sincronia, snapshots visuais e audição dos trechos alterados.
5. **Regra Zero Boca Muda & Legenda 100% Verbatim (Teasers `9:16`):** Teasers com locução em off usam **apenas planos sem fala labial** (mapeados via `PySceneDetect`), trilha única contínua com *auto-ducking* e legendas **exatamente palavra por palavra** (nunca resumir ou parafrasear).

---

## 2. Fluxo Operacional em 8 Fases (3 Portões de Aprovação)

### Fase 1 — Bíblia da Série & Identidade
- Criar/consultar `biblia_da_serie.md`: arco da temporada, paleta, referências fixas (*face-locking*), prompt mestre de estilo (sem marcas de terceiros) e **tabela imutável de vozes Gemini TTS**.
- Ver template e checklist em [references/biblia-e-guardrails.md](references/biblia-e-guardrails.md).

### Fase 2 — Roteiro & Storyboard Blindado
- Escrever cena a cena separando claramente `[NARRAÇÃO EM OFF]` (planos ilustrados/sem fala labial) vs. `[DIÁLOGO EM CENA]` (clipes de `8–10s` com falas curtas de `8–11` palavras em 1 única oração fluida, evitando duas orações com `?!`, palavras quase gêmeas como `tudo`/`todos` e homógrafos ou armadilhas fonéticas em PT-BR como `força`, `dobro`, `cânions`, `sede`, `jogo`, `acordo`).
- **Regra "1 Problema Único + Vínculo Causal Direto":** em episódios curtos (`~3–5 min`), proibido empilhar 2 problemas concorrentes ou deixar o nexo problema→solução implícito. Declarar no topo do Gate 1 a cadeia **`Problema Único → Por que a Solução o resolve diretamente → Prova Visual na cena`**, cortando `20–30%` de narração redundante (*se a imagem mostra, a narração cala ou adiciona dado novo*) e variando o arco narrativo entre episódios.
- Aplicar checklist anti-erro e rodar `python scripts/validar_prompts_video.py` antes de aprovar o storyboard/prompts.

> **GATE 1 (Aprovação Criativa):** Apresente Bíblia/atualizações, roteiro e storyboard para aprovação antes de gerar imagens, vozes ou clipes.

### Fase 3 — Direção de Arte (Keyframes `16:9`)
- Gerar *character sheets* primeiro e depois os keyframes `1920x1080` citando sempre as referências fixas da Bíblia.

### Fase 4 — Elenco de Vozes (Gemini TTS) & Trilhas por Clima
- Gerar narração e falas em off com `gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts` (usando `api_version="v1beta"`, **hard timeout de 22s por subprocesso + retry automático**, grafia fonética explícita para nomes próprios e vozes exatamente conforme a Bíblia).
- Separar biblioteca de trilhas por clima emocional (`aventura`, `vilao`, `emocional`, `magica`).

> **GATE 2 (Aprovação de Mídia-Base):** Apresente keyframes e amostras de voz/trilha antes de gerar os clipes 3D.

### Fase 5 — Animação & Lip-Sync (**1ª Opção: Gemini Web — Neon Alto** | *2ª Opção: Google Flow / Veo 3.1*)
- **1ª Opção Oficial:** gerar clipes via **Gemini Web (modelo Neon no modo Alto)** anexando o Start Frame `cena_XX.jpg` com Template V2 + Blindagem Anti-Morphing. Entrega **`10s` (`24fps`, `AAC 48kHz`, zero marca-d'água)**, melhor aderência de câmera, física estável e menos troca de falante; na montagem (Fase 6), o FFmpeg aplica upscale `Lanczos` limpo de `720p` → `1080p`.
- **2ª Opção / Fallback (Google Flow — Veo 3.1):** usar quando a cota diária do Gemini Web encerrar **ou** quando um keyframe insistir em morphing/contaminação no Gemini Web; conferir manualmente **`Veo 3 / Veo 3.1`**, **`16:9`**, **`1080p`** e **`8s`** em **Frames to Video** (trava `f0` pixel a pixel) e aplicar o Cinturão Anti-Desperdício (re-dublagem na voz oficial TTS da Bíblia com `-c:v copy`).
- Gerar apenas as cenas com atuação/diálogo; manter narrações descritivas em planos limpos sem fala labial (que depois também abastecem os Teasers!).
- **Checklist Obrigatório de Geração (Antes de Gastar Créditos):**
  1. **Higiene de Sessão (Anti-Contaminação de Memória):** abrir **1 chat novo no Gemini Web por clipe** (reutilizar chats antigos ou manter memória de cenas anteriores ativa injeta objetos estranhos no clipe atual).
  2. **Linter Automático Pré-Gate 2:** rodar obrigatoriamente `python scripts/validar_prompts_video.py` com **`0` erros bloqueantes** antes de entregar qualquer prompt ao criador.
  3. **Start Frame & Anti-Morphing de Fundo (Trava de Tripé):** anexar o keyframe aprovado (`cena_XX.jpg`) iniciando o prompt com `Animate the EXACT attached start frame on a locked-off static tripod camera (zero camera drift, zero background redesign). Keep 100% of the background, lighting, sky, and stationary objects unchanged from the attached image.` Nunca re-descrever o cenário nem usar negações no corpo do prompt (deixar restrições curtas só em `Exclude:`).
  4. **Anti-Eco, Blindagem Vocal & Uniformidade entre Motores:** incluir **gênero + idade + timbre + exclusão explícita** (ex.: `unmistakable 9-year-old child BOY voice, male child voice, NOT female, NOT adult`; `deep, theatrical, raspy ADULT MALE villain voice`). Usar **1 oração curta e fluida (`8–11` palavras)** sem `?!` e sem palavras quase gêmeas; **nunca** escrever meta-instruções de contagem ou negação de repetição (`"speaks once"`, `"Exclude: repeating words, speaking twice"` — elas ativam loop de eco). Nunca dividir o mesmo personagem falante entre Gemini Web e Flow sem equalizar a voz na mesma referência TTS.
  5. **1 Falante por Cena, Articulação Animal & Zero Texto:** declarar claramente qual personagem fala, manter ouvintes com estado físico positivo fechado (nunca usar `"does not talk"`). Para animais de focinho longo, declarar explicitamente `clearly opens and closes his muzzle and lower jaw naturally in tight lip-sync`. Terminar com `Exclude: subtitles, on-screen text, background music...`
  6. **Anti-Pop-in, Quantificação OpenCV & Auditoria em 4 Eixos:** evitar figurantes humanos minúsculos (`< 6%` da altura do quadro) no fundo de keyframes animados. Na auditoria de cada clipe, validar via OpenCV **`diff_f0_vs_keyframe <= 25`** e **`diff_bg_lateral <= 6`**, e inspecionar `t=0s`, `t=5s` e `t=9s` em **4 eixos**: `Lip-sync`, `Objetos (sem sumiço/duplicação)`, `Fundo esquerdo/direito (zero pop-in/pop-out)` e `Identidade/Continuidade`.
  7. **Cinturão Anti-Desperdício v2 (0 créditos extras):**
     - **Variação de timbre com visual/lip-sync aprovado:** não regerar — corrigir na Fase 7 via re-dublagem cirúrgica anti-drift (`Gemini TTS` da Bíblia + `-c:v copy`).
     - **Gagueira ou palavra duplicada no áudio:** **nunca cortar frames do vídeo** (causa salto visual em água/movimento); manter o vídeo intacto (`-c:v copy`) e substituir apenas a janela da sílaba repetida no áudio por ambiente limpo do próprio clipe (crossfade `15–25 ms`).
     - **Pop-in / artefato fantasma na borda de fundo (câmera tripé estática):** aplicar máscara Gaussiana suave via OpenCV com o frame `0.0s` limpo sobre a zona afetada (`-c:a copy`, `0` créditos).

### Fase 6 — Embalagem Lossless (HyperFrames + FFmpeg `-c copy`)
- Sempre preservar o vídeo original em `youtube2/` antes de embalar.
- Renderizar no **HyperFrames** apenas o **Title Card (`4.5s`)** e o **End Card (`7.5s`)** (`npx hyperframes check --json` = `0` erros), alinhar **apenas os dois cartões** ao perfil do miolo (`High@L4.0`, `yuvj420p`, `24fps`, `timescale 12288`, `AAC 48kHz`) e juntar via `-f concat -safe 0 -i lista.txt -c copy -movflags +faststart`.
- Script pronto: [scripts/embalar_episodio_hf.py](scripts/embalar_episodio_hf.py).

### Fase 7 — Auditoria Dupla & Correção Cirúrgica Anti-Drift
1. **Auditoria Integral de Elenco (FFmpeg + IA):**
   ```powershell
   python scripts/auditar_elenco_audio.py "<episodio.mp4>" "<NomeGuardiao>"
   ```
   Mapeia 100% das falas, mede `LUFS`, `F0` (pitch) e graves e compara contra a Bíblia para flagrar qualquer *Voice Drift* ou troca de voz.
2. **Revisão Audiovisual (`gemini-4-neon` — `static` `fps=4` para clipes `<=20s`; `processing="agentic"` para episódios completos, 16 itens):**
   ```powershell
   python scripts/analisar_video_agentic.py "<episodio.mp4>"
   ```
3. Se houver troca de voz em **cenas estáticas/sem close labial**, corrigir em **um único passe** usando a **Regra Anti-Drift** (`[0:a]` direto do MP4 + `aresample=async=1:first_pts=0` + `-c:v copy`) e auditar todos os trechos + sincronia (`<= ±0.05s`) antes de entregar.
- Detalhes completos em [references/audio-qa-e-anti-drift.md](references/audio-qa-e-anti-drift.md).

> **GATE 3 (Entrega do Episódio Master):** Entregue o episódio `16:9` embalado e auditado + backup preservado + relatório de QA.

### Fase 8 — Pacote de Lançamento (Teasers & Shorts `9:16` para Celular)
1. **Gate de Seleção de Cortes:** propor opções de ângulo/roteiro antes de renderizar.
2. Rodar **`PySceneDetect`** (`ContentDetector`) para listar todos os planos reais e escolher **6–8 planos 100% sem fala labial**.
3. Gerar **4 blocos curtos de locução de trailer** na Narradora oficial (`Aoede`, `atempo=1.06–1.08`), mixar sobre **uma única trilha contínua** com `sidechaincompress` (*auto-ducking*, `-16 LUFS`).
4. Montar em **`1080x1920` tela cheia** com **frame `0` já iluminado** (sem fade-in preto), pan suave por cena, legendas ASS **100% verbatim** na zona segura do celular (`MarginV=360`, `MarginR=130`) e **CTA animado de `3.6s` no HyperFrames** via `-c copy`. Exportar em **codec Meta-safe** (`libx264 -pix_fmt yuv420p -color_range tv -b:v 3100k..3800k -maxrate 4400k -movflags +faststart`) para compatibilidade direta com YouTube Shorts e Instagram Reels (`rupload.facebook.com`, evitando `HTTP 400` de `yuvj420p`/`>5 Mbps`).
5. Validar `0` erros FFmpeg, `-16 LUFS` e inspecionar snapshots visuais antes da entrega.
- Receita passo a passo em [references/fabrica-teasers-shorts.md](references/fabrica-teasers-shorts.md) e template em [scripts/gerar_teaser_9x16.py](scripts/gerar_teaser_9x16.py).

---

## 3. Referências e Scripts Inclusos nesta Skill

- **Bíblia & Guardrails:** [references/biblia-e-guardrails.md](references/biblia-e-guardrails.md)
- **Auditoria 16 Itens & Correção Anti-Drift:** [references/audio-qa-e-anti-drift.md](references/audio-qa-e-anti-drift.md)
- **Fábrica de Teasers/Shorts (`9:16`):** [references/fabrica-teasers-shorts.md](references/fabrica-teasers-shorts.md)
- **Scripts reutilizáveis:** `scripts/analisar_video_agentic.py`, `scripts/auditar_elenco_audio.py`, `scripts/embalar_episodio_hf.py`, `scripts/gerar_teaser_9x16.py`.
- **Skills complementares (referenciar quando aplicável):** `hyperframes`, `captions-overlay`, `seam-craft`, `gemini-api-dev`.
