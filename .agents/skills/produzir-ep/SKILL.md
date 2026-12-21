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

- **`03_keyframes_3d`:** gere os 10 keyframes `16:9` via `image-generator` usando **folha de personagem travada obrigatória** da Bíblia (e cenas anteriores para continuidade de objetos), respeitando **escala fixa do Guardião** e **estado exato do Colar de Sementes por cena**. Aplique a **Fórmula Ouro** em cenas de diálogo (falante sozinho em 1º plano nítido, ouvintes/fundo em desfoque cinematográfico). Execute `python scripts/gerar_folha_contato.py <pasta_ep>/imagens <pasta_ep>/folha_contato.jpg "<TITULO>"` e inspecione visualmente a Folha de Contato (validando continuidade, colar, escala e 100% shader 3D CGI sem deriva 2D) antes de aprovar.
- **`04_audios_tts`:** gere todas as narrações e falas em off via Gemini TTS (`api_version="v1beta"`, subprocesso com hard timeout de `22–35s`, vozes 100% conformes à Bíblia). Evite palavras ambíguas ou que derrubem o `F0` em personagens jovens.
- **`05_gate2_midia_base`:** apresente a Folha de Contato + lista de WAVs + prompts de vídeo (**Gemini Web Neon Alto — 1ª opção** / Flow fallback) no **Template Oficial V2** (em inglês com falas curtas de `10–14 palavras` sem homógrafos ambíguos, câmera primeiro, estado físico fechado positivo para ouvintes, camada `Audio:` + `says:`, `Exclude:` no fim) para aprovação do criador (Gate 2).
- **`06_clipes_flow`:** gere os clipes de diálogo usando **Gemini Web (Neon Alto — 1ª opção oficial, `16:9`, `24fps`, `10s`, zero marca-d'água, upscale Lanczos para `1080p` na montagem)** ou **Google Flow (Veo 3.1, 2ª opção / fallback)**. Inspecione cada `cenaXX.mp4` entregue em `clipes_flow/` (`ffprobe`, SHA256 anti-duplicidade, grids de frames via `ffmpeg`, janelas de silêncio e `python scripts/analisar_video_agentic.py` usando `gemini-4-neon` em modo `static` `fps=4` automático para clipes `<=20s`). Nunca mande regerar apenas por variação de timbre se o visual/lip-sync estiver aprovado.
- **`07_montagem_e_embalagem`:** monte o episódio `16:9` Full HD (`24fps`, `High@L4.0`, `yuvj420p`, `timescale 12288`) usando **Ken Burns 100% sub-pixel via OpenCV `cv2.warpAffine` (`INTER_CUBIC`)** (nunca `zoompan` do FFmpeg), 4 trilhas com auto-ducking (`-16 LUFS`), preserve backup em `paths.backup_videos_dir` e embale Title Card (`4.5s`) + **End Card claro padrão Ep. 01** (`7.5s`, alto contraste para a pergunta *Conversa em Família*) no HyperFrames via `-c copy`. Gere também o arquivo **`.srt` manual revisado** do episódio. Valide `0` erros de decodificação FFmpeg e snapshots dos cartões.
- **`08_auditoria_dupla_gate3`:** execute `scripts/auditar_elenco_audio.py` e `scripts/analisar_video_agentic.py` (`gemini-4-neon` com `processing="agentic"` automático para episódios `>20s`). Se houver *Voice Drift* ou desvio vocal, corrija na origem ou via correção cirúrgica anti-drift (`[0:a]` direto do MP4 + `aresample=async=1:first_pts=0` + `-c:v copy`). Entregue Gate 3.
- **`09_teaser_9x16` + Thumbnail Oficial:**
  - Apresente 2 opções de roteiro `9:16` (Opção A para YouTube Shorts + Opção B para Instagram Reels) mapeando planos **100% Zero Boca Muda** via `PySceneDetect`.
  - Gere em `1080x1920` com legendas `100% verbatim` sobre **caixa/sombra semitransparente padrão**, zona segura celular (`MarginV=360, MarginR=130`), CTA HyperFrames `3.6s` com `@handle` do canal (`-c copy`), `-16 LUFS`, `0` erros FFmpeg e inspeção visual de snapshots. Nomeie claramente os 2 cortes (`short_epXX_aventura.mp4` vs. `reel_epXX_familia.mp4`).
  - Gere a **Thumbnail oficial `16:9`** em `paths.delivery_art_dir` (`thumb_epXX.jpg` + `thumb_epXX_final.jpg` em `1280x720` no padrão de `docs/MARCA.md`) e valide visualmente.
  - **Organização de arquivos:** salve novos vídeos para revisão na raiz `paths.delivery_dir` (o criador move os aprovados para `paths.delivery_episodes_dir` ou `paths.delivery_shorts_dir`).

## Regra de Passagem de Bastão
Ao concluir o episódio, atualize `<pasta_ep>/estado.json`, registre tempo/créditos/refações em `estrategia/LEDGER_PRODUCAO.tsv`, adicione o evento de hand-off em `docs/handoffs.jsonl`, atualize `docs/CATALOGO.md` e registre novos aprendizados em `docs/APRENDIZADOS.md`. Informe o status objetivo (`CONCLUÍDO` / `BLOQUEADO`) e sinalize a **Estação 3 — Agente de Distribuição** (`/distribuir`).
