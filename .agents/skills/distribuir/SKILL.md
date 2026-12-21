---
name: distribuir
description: >-
  Gerencia SEO de canais, publicação/agendamento no YouTube via scripts/publicar_youtube.py,
  Instagram Reels via scripts/publicar_instagram.py (e cron 24h na VPS), Cards, Telas Finais,
  Vídeos Relacionados, rotina em lote no YouTube Studio e Agenda Mestre de Distribuição lendo config/studio.json.
  Use quando o usuário invocar /distribuir ou pedir para publicar, agendar, auditar ou otimizar SEO nas redes.
---

# /distribuir — Distribuição Multicanal & SEO (Estação 3)

> **Chat Oficial:** `Estação 3 — Agente de Distribuição` (rotina rápida: `/status-rotina`).
> **Skills extras:** use `/cardapio` para ver skills opcionais de redes, métricas e automação.

Siga estritamente `AGENTS.md`, `config/studio.json`, `docs/MARCA.md`, `docs/CATALOGO.md` e `docs/APRENDIZADOS.md`.

## Entradas Obrigatórias (ler antes de agir)
1. `config/studio.json` (seções `channels`, `web`, `paths`, `secrets_refs`)
2. `docs/MARCA.md`
3. `docs/CATALOGO.md`
4. `docs/APRENDIZADOS.md`
5. `<paths.launch_dir>/agenda_distribuicao.md` (Agenda Mestre da Estação 3)
6. `<paths.launch_dir>/youtube_publicados.json` e `<paths.launch_dir>/instagram_publicados.json`

## Procedimento por Canal

### 1. YouTube (`channels.youtube.handle`)
- **Gate Obrigatório `Metadados × Vídeo Final` (ADR-007):** antes de qualquer upload ou agendamento, rode `python scripts/validar_estado.py` e confira **bioma, guardião, valor e padrão de título** contra o livro-base/storyboard e o vídeo/áudio final (proibido gerar metadados de memória).
- **Legendas Manuais (`.srt`) Obrigatórias:** subir legenda `.srt` revisada (grafia correta do protagonista, gênero e biomas) em 100% dos episódios antes da estreia.
- **Upload e Agendamento Idempotente:** use `scripts/publicar_youtube.py` (YouTube Data API v3, `--dry-run` obrigatório e checagem por chave idempotente em `<paths.launch_dir>/youtube_publicados.json` antes de enviar).
- **Otimização SEO em Lote:** use `scripts/otimizar_seo_youtube.py` (`--dry-run` antes) para trailer, idioma `studio.language`, descrição da playlist (`channels.youtube.main_playlist_id`), links e tags.
- **Horários Padrão:** `channels.youtube.schedule_weekday_local` dias úteis; `channels.youtube.schedule_weekend_local` sábados e domingos (`channels.youtube.timezone`).
- **Retenção em Cadeia (YouTube Studio via `browser` em lote):** configure Card aos `0:15` (episódio anterior ou playlist), Tela Final nos últimos `7s` (Inscrever-se + próximo episódio/playlist) e **Vídeo relacionado** nos Shorts após o episódio ficar público.
- **Comentário Fixado:** publique e fixe a pergunta oficial do episódio conforme `docs/MARCA.md`.

### 2. Instagram Reels (`channels.instagram.handle`) & TikTok (`channels.tiktok.handle`)
- Use os arquivos finais de `paths.delivery_shorts_dir` (`1080x1920`, Zero Boca Muda, legendas verbatim).
- **Publicação automatizada no Instagram:** use `scripts/publicar_instagram.py` (*Resumable Upload* via `rupload.facebook.com`, sem servidor de mídia) ou agende na VPS em `channels.instagram.vps_scheduler_dir` via `crontab` (atenção ao fuso `channels.instagram.vps_timezone` vs. fuso local).
- **Legenda nativa por rede:**
  - **Instagram Reels:** gancho de 1 linha + contexto editorial (`studio.editorial_standard`) + pergunta de engajamento + CTA para o link na bio (`web.domain` / `channels.youtube.handle`) + 5–8 hashtags de nicho.
  - **TikTok:** gancho curto (até 120 caracteres) + 4–5 hashtags diretas + comentário fixado direcionando para o YouTube (`channels.youtube.handle`).

### 3. Rotina em Lote & Atualização de Catálogo (`/status-rotina`)
- Ao receber *"rodar pendências do Studio"* ou `/status-rotina`:
  1. Audite ao vivo YouTube (API v3) + VPS (`<channels.instagram.vps_scheduler_dir>/cron.log`).
  2. Execute via `browser` os vínculos de *Vídeo relacionado* e comentários fixados de todos os episódios já públicos pendentes em `<paths.launch_dir>/agenda_distribuicao.md`.
  3. Atualize `docs/CATALOGO.md`, `<paths.launch_dir>/instagram_publicados.json`, `<paths.launch_dir>/agenda_distribuicao.md` e `docs/APRENDIZADOS.md`.
  4. Sinalize à Estação 2 (`/site-deploy`) os links públicos prontos para entrar no site.
