---
name: status-producao
description: >-
  Aciona o Agente de Produção (Estação 1) para auditar todos os episódios em produção,
  ler config/studio.json, docs/CATALOGO.md e os arquivos estado.json ativos, conferir entregas
  nas pastas de entrega e artes, e listar o painel BLUF de status e próximas ações da esteira 3D.
  Use quando o usuário invocar /status-producao ou pedir o panorama da produção de episódios.
---

# /status-producao — Rotina do Agente de Produção (Estação 1)

> **Escopo:** Estação 1 — Produção Audiovisual (`AGENTS.md`). Nunca misturar com deploy do site (Estação 2) nem agendamento/publicação nas redes (Estação 3).
> **Skills extras:** use `/cardapio` para ver skills opcionais recomendadas para esta estação.

## Passos Obrigatórios ao Executar `/status-producao`

1. **Ler Configuração & Estado da Produção:**
   - `config/studio.json` (pastas de entrega, episódios, sagas e backup)
   - `docs/CATALOGO.md`
   - `docs/APRENDIZADOS.md`
   - Todos os arquivos `estado.json` em `paths.episodes_dir` e `paths.sagas_dir` (se existir).
2. **Conferir Entregas Reais em Disco (usando caminhos de `config/studio.json`):**
   - Episódios aprovados em `paths.delivery_episodes_dir`
   - Arquivos em revisão na raiz `paths.delivery_dir`
   - Teasers/Shorts/Reels em `paths.delivery_shorts_dir`
   - Thumbnails oficiais (`thumb_epXX_final.jpg`) em `paths.delivery_art_dir`
   - Backups preservados em `paths.backup_videos_dir`
3. **Entregar Painel BLUF:**
   - Tabela enxuta por episódio: **Ep.** | **Etapa Atual** | **Vídeo `16:9`** | **Teasers `9:16`** | **Thumb** | **Próxima Ação**.
   - Indicar claramente qual comando executar em seguida (`/produzir-ep`, `/novo-episodio`, `/nova-saga` ou passagem de bastão para a **Estação 3 — Agente de Distribuição**).
