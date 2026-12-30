---
name: produzir-ep
description: >-
  Agente de Produção (Estação 1). Executa a próxima etapa pendente de produção 3D
  de um episódio lendo config/studio.json e seu estado.json: Keyframes 3D + Folha de Contato,
  Áudios Gemini TTS, prompts/auditoria de Clipes de Vídeo (Gemini Web Neon Alto / Flow fallback), Montagem sub-pixel OpenCV +
  Embalagem HyperFrames (-c copy), Auditoria Dupla (Elenco + gemini-4-neon), Teasers/Reels 9:16
  e Thumbnail oficial 1280x720. Use quando o usuário invocar /produzir-ep ou pedir para avançar a produção.
---

# /produzir-ep — Agente de Produção (Estação 1)

> **Escopo:** Estação 1 — Produção Audiovisual (`AGENTS.md`). Nunca misturar com deploy do site (Estação 2) nem agendamento/publicação nas redes (Estação 3).
> **Skills extras:** use `/cardapio` para ver skills opcionais de vídeo, legendas, mídia e edição.

Siga estritamente `AGENTS.md`, `config/studio.json`, `docs/APRENDIZADOS.md` e a skill `novel-series-studio`.

## Entradas Obrigatórias (ler antes de agir)
1. `config/studio.json`
2. `<pasta_ep>/estado.json` (identifique a primeira etapa com `status` diferente de `"aprovado"`)
3. `docs/APRENDIZADOS.md`
4. Bíblia da saga ativa (`biblia_da_serie.md` ou `<paths.sagas_dir>/sagaXX/biblia.md`)

## Roteamento Automático por Etapa do `estado.json`
Execute **apenas a próxima etapa pendente** e atualize o `estado.json` ao concluir:

- **`03_keyframes_3d`:** gere os 10 keyframes `16:9` via `image-generator` usando **folha de personagem travada obrigatória** da Bíblia (e cenas anteriores para continuidade de objetos), respeitando **escala fixa do elenco**, **elementos de continuidade cena a cena definidos na Bíblia** e **Anti-Pop-in** (evitar figurantes humanos minúsculos `< 6%` da altura do quadro no fundo de cenas animadas). Aplique a **Fórmula Ouro** em cenas de diálogo (falante sozinho em 1º plano nítido, ouvintes/fundo em desfoque cinematográfico). Execute `python scripts/gerar_folha_contato.py <pasta_ep>/imagens <pasta_ep>/folha_contato.jpg "<TITULO>"` e inspecione visualmente a Folha de Contato (validando continuidade, escala, ausência de figurantes minúsculos e 100% shader 3D CGI sem deriva 2D) antes de aprovar.
- **`04_audios_tts`:** gere todas as narrações e falas em off via Gemini TTS (`api_version="v1beta"`, subprocesso com hard timeout de `22–35s`, vozes 100% conformes à Bíblia). Evite palavras ambíguas ou que derrubem o `F0` em personagens jovens.
- **`05_gate2_midia_base`:** apresente a Folha de Contato + lista de WAVs + prompts de vídeo (**Gemini Web Neon Alto — 1ª opção** / Flow fallback) no **Template Oficial V2 + Blindagem Anti-Morphing** (iniciar com `Animate the EXACT attached start frame on a locked-off static tripod camera...`, usar a frase genérica travada `Keep 100% of the background, lighting, sky, and stationary objects unchanged from the attached image.` **sem re-descrever o cenário nem usar negações no corpo**, falas curtas de `8–11 palavras` em 1 oração fluida sem `?!`, sem palavras quase gêmeas e sem homógrafos ambíguos PT-BR, proibido usar meta-instruções de contagem/negação de fala como `"speaks once"` ou `"Exclude: repeating words"`, estado físico fechado positivo para ouvintes, `clearly opens and closes his muzzle and lower jaw naturally in tight lip-sync` para animais de focinho longo, camada `Audio:` + `says:`, `Exclude:` curto no fim). **Obrigatório:** rodar `python scripts/validar_prompts_video.py` com `0` erros antes de entregar qualquer prompt ao criador (Gate 2) e orientar **1 chat novo no Gemini Web por clipe** + **fallback Flow (`Frames to Video`) com re-dublagem TTS da Bíblia (`-c:v copy`) se um keyframe insistir em morphing** + **nunca dividir o mesmo personagem falante entre Gemini Web e Flow sem equalizar a voz**.
- **`06_clipes_flow`:** gere os clipes de diálogo usando **Gemini Web (Neon Alto — 1ª opção oficial, `16:9`, `24fps`, `10s`, zero marca-d'água, upscale Lanczos para `1080p` na montagem)** ou **Google Flow (Veo 3.1, 2ª opção / fallback)**. Inspecione cada `cenaXX.mp4` entregue em `clipes_flow/` (`ffprobe`, SHA256 anti-duplicidade, validação quantitativa OpenCV **Anti-Morphing**: `diff_f0_vs_keyframe <= 25` e `diff_bg_lateral <= 6`, grids de frames via `ffmpeg`, janelas de silêncio e auditoria visual em **4 eixos**: `Lip-sync`, `Objetos em mão/chão sem sumiço ou duplicação`, `Fundo esquerdo/direito sem pop-in/pop-out entre t=0s, 5s e 9s` e `Identidade/Continuidade`). **Cinturão Anti-Desperdício v2 (`0` créditos):** nunca regere apenas por variação de timbre se o visual/lip-sync estiver aprovado (use re-dublagem TTS `-c:v copy`); em gagueira/eco pontual, **não corte frames do vídeo** — troque apenas a sílaba duplicada no áudio por ambiente limpo (`-c:v copy`, crossfade `15–25 ms`); em pop-in fantasma isolado na borda de fundo estático, remova com máscara Gaussiana OpenCV do frame `0.0s` (`-c:a copy`).
- **`07_montagem_e_embalagem`:** monte o episódio `16:9` Full HD (`24fps`, `High@L4.0`, `yuvj420p`, `timescale 12288`) usando **Ken Burns 100% sub-pixel via OpenCV `cv2.warpAffine` (`INTER_CUBIC`)** (nunca `zoompan` do FFmpeg), 4 trilhas com auto-ducking (`-16 LUFS`), preserve backup em `paths.backup_videos_dir` e embale Title Card (`4.5s`) + **End Card no padrão visual de `docs/MARCA.md`** (`7.5s`, alto contraste e texto final obrigatoriamente em **pergunta aberta terminando em `?`**) no HyperFrames via `-c copy`. Gere também o arquivo **`.srt` manual revisado** do episódio. Valide `0` erros de decodificação FFmpeg e snapshots dos cartões.
- **`08_auditoria_dupla_gate3`:** execute `scripts/auditar_elenco_audio.py` e `scripts/analisar_video_agentic.py` (`gemini-4-neon` com `processing="agentic"` automático para episódios `>20s`). Se houver *Voice Drift* ou desvio vocal, corrija na origem ou via correção cirúrgica anti-drift (`[0:a]` direto do MP4 + `aresample=async=1:first_pts=0` + `-c:v copy`). Entregue Gate 3.
- **`09_teaser_9x16` + Thumbnail Oficial:**
  - Apresente 2 opções de roteiro `9:16` (Opção A para YouTube Shorts + Opção B para Instagram Reels) mapeando planos **100% Zero Boca Muda** via `PySceneDetect`.
  - Gere em `1080x1920` com **frame `0` já iluminado** (sem fade-in preto), **codec Meta-safe nativo** (`libx264 -pix_fmt yuv420p -color_range tv -b:v 3100k..3800k -maxrate 4400k -movflags +faststart`, evitando `yuvj420p` e `>5 Mbps` que falham no `rupload` do Instagram), legendas `100% verbatim` sobre **caixa/sombra semitransparente padrão**, zona segura celular (`MarginV=360, MarginR=130`), CTA HyperFrames `3.6s` com `@handle` do canal (`-c copy`), `-16 LUFS`, `0` erros FFmpeg e inspeção visual de snapshots. Nomeie claramente os 2 cortes (`short_epXX_aventura.mp4` vs. `reel_epXX_familia.mp4`).
  - Gere a **Thumbnail oficial `16:9`** em `paths.delivery_art_dir` (`thumb_epXX.jpg` + `thumb_epXX_final.jpg` em `1280x720` no padrão de `docs/MARCA.md`, com alto contraste nos textos principais e sem subtítulos minúsculos ilegíveis no celular) e valide visualmente.
  - **Organização de arquivos:** salve novos vídeos para revisão na raiz `paths.delivery_dir` (o criador move os aprovados para `paths.delivery_episodes_dir` ou `paths.delivery_shorts_dir`).

## Regra de Passagem de Bastão
Ao concluir o episódio, atualize `<pasta_ep>/estado.json`, registre tempo/créditos/refações em `estrategia/LEDGER_PRODUCAO.tsv`, adicione o evento de hand-off em `docs/handoffs.jsonl`, atualize `docs/CATALOGO.md` e registre novos aprendizados em `docs/APRENDIZADOS.md`. Informe o status objetivo (`CONCLUÍDO` / `BLOQUEADO`) e sinalize a **Estação 3 — Agente de Distribuição** (`/distribuir`).
