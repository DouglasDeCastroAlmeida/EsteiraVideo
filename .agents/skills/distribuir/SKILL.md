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

### 2. Instagram Reels (`channels.instagram.handle`) & Outras Redes Verticais
- Use os arquivos finais de `paths.delivery_shorts_dir` (`1080x1920`, Zero Boca Muda, legendas verbatim).
- **Publicação automatizada no Instagram:** use `scripts/publicar_instagram.py` (*Resumable Upload* via `rupload.facebook.com`, sem servidor de mídia) ou agende na VPS em `channels.instagram.vps_scheduler_dir` via `crontab` (atenção ao fuso `channels.instagram.vps_timezone` vs. fuso local). **Trava de Codec Meta-Safe:** validar antes do envio que o MP4 usa `libx264`, `-pix_fmt yuv420p`, `-color_range tv`, bitrate `<= 3.8 Mbps` (`-maxrate 4400k`) e `-movflags +faststart`; nunca subir `yuvj420p` acima de `5 Mbps` (causa `HTTP 400 ProcessingFailedError` no `rupload`).
- **Regra de Funil (1 Destino Único):** toda legenda e CTA em redes de descoberta deve apontar para **1 único destino principal** (episódio completo no canal principal `channels.youtube.handle`), sem diluir cliques entre múltiplos links; não abrir novos canais (ex.: TikTok) enquanto o funil primário não comprovar conversão.
- **Legenda nativa:** gancho/conflito em 1 linha + 1 pergunta direta de engajamento + CTA único no fim para `channels.youtube.handle` + 5–8 hashtags de nicho.

### 3. Triagem & Resposta de Comentários (Instagram + YouTube com Aprovação Humana)
- Use `scripts/gerenciar_comentarios.py` (`--listar --json`, `--responder-um` e marcação `IGNORADO` com trava idempotente em `<paths.launch_dir>/comentarios_respondidos.json`) respeitando `<paths.launch_dir>/perfis_conhecidos.json` (tom próximo/natural para família e amigos; funil de 1 destino para visitantes novos).
- **Automação 24×7 na VPS via `agy remote-control`:** rode o `schedule` nativo (`IsDaemon: true`) **dentro da própria sessão** do chat dedicado na VPS (nunca via `agy -p` externo, que fica fora do cache mobile/web). Com `antigravity-cli-daemon.service` + `Linger=yes` ativos no usuário de automação, os agendamentos `IsDaemon: true` sobrevivem ao reboot da VPS — sempre confira `manage_task (list)` antes de recriar para não duplicar. Exija sempre aprovação humana (`Aprovado`) antes de responder; marque comentários negativos/trolls como `IGNORADO` para não reaparecerem.

### 4. Rotina em Lote & Atualização de Catálogo (`/status-rotina`)
- Ao receber *"rodar pendências do Studio"* ou `/status-rotina`:
  1. Audite ao vivo YouTube (API v3) + VPS (`<channels.instagram.vps_scheduler_dir>/cron.log`).
  2. Execute via `browser` os vínculos de *Vídeo relacionado* e comentários fixados de todos os episódios já públicos pendentes em `<paths.launch_dir>/agenda_distribuicao.md`.
  3. Atualize `docs/CATALOGO.md`, `<paths.launch_dir>/instagram_publicados.json`, `<paths.launch_dir>/agenda_distribuicao.md` e `docs/APRENDIZADOS.md`.
  4. Sinalize à Estação 2 (`/site-deploy`) os links públicos prontos para entrar no site.
