---
name: status-rotina
description: >-
  Aciona o Agente de Distribuição (Estação 3) para auditar ao vivo YouTube e agendador de Instagram
  configurados em config/studio.json, listar pendências da Agenda Mestre e executar em lote as ações
  de pós-estreia no YouTube Studio via browser (Vídeo relacionado nos Shorts e Comentário Fixado).
  Use quando o usuário invocar /status-rotina ou pedir para rodar as pendências de distribuição.
---

# /status-rotina — Rotina do Agente de Distribuição (Estação 3)

> **Escopo:** Estação 3 — Distribuição & Redes (`AGENTS.md`). Nunca misturar com produção 3D (Estação 1) nem deploy do site (Estação 2).
> **Skills extras:** use `/cardapio` para ver skills opcionais de distribuição e automação.

## Passos Obrigatórios ao Executar `/status-rotina`

1. **Ler Configuração & Estado Local:**
   - `config/studio.json` (seções `channels`, `web`, `paths`, `secrets_refs`)
   - `<paths.launch_dir>/agenda_distribuicao.md`
   - `docs/CATALOGO.md`
   - `<paths.launch_dir>/youtube_publicados.json`
2. **Auditar YouTube Ao Vivo (API v3 — somente leitura):**
   - Verificar `privacyStatus`, `publishAt`, `viewCount`, `commentCount` de todos os vídeos listados em `<paths.launch_dir>/youtube_publicados.json`.
   - Conferir ordem da Playlist `channels.youtube.main_playlist_id`.
3. **Auditar Instagram na VPS (`web.vps_host`) & Coletar Métricas Diárias:**
   - Ler `<channels.instagram.vps_scheduler_dir>/cron.log` e `<channels.instagram.vps_scheduler_dir>/lancamento/instagram_publicados.json` via SSH (nunca exibir tokens ou `secrets_refs.env_file`).
   - Sincronizar novos Reels publicados para `<paths.launch_dir>/instagram_publicados.json` local e `docs/CATALOGO.md`.
   - Conferir comentários pendentes via `python scripts/gerenciar_comentarios.py --listar` (ou status da triagem na VPS) e manter `<paths.launch_dir>/comentarios_respondidos.json` sincronizado.
   - Executar `python scripts/coletar_metricas.py` para empilhar a fotografia diária em `<paths.launch_dir>/metricas_diarias.csv` e atualizar `<paths.launch_dir>/comparativo_estrategia.md`.
4. **Identificar Pendências de Pós-Estreia (YouTube Studio):**
   - Listar todos os episódios já `public` cujo Short ainda não tem *Vídeo relacionado* vinculado ou cujo comentário fixado está ausente (`comments == 0`).
   - Se houver pendências e o usuário aprovar (ou se o comando já pedir execução direta), delegar ao subagente `browser` para executar em lote no YouTube Studio.
5. **Atualizar Documentos & Entregar Painel BLUF:**
   - Atualizar `<paths.launch_dir>/agenda_distribuicao.md`, `docs/CATALOGO.md` e registrar novos aprendizados em `docs/APRENDIZADOS.md`.
   - Responder com: (a) tabela resumida de **Publicado/Concluído** e **Pendências**, e (b) **tabela detalhada linha por linha de todos os próximos agendamentos futuros (YouTube + Instagram VPS)** com Data/Hora BRT, Item, Plataforma e ID/Status (nunca comprimir episódios futuros numa única linha).
