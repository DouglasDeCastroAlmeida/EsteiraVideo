---
name: status-site
description: >-
  Aciona o Agente de Engenharia Web (Estação 2) para auditar ao vivo o site configurado em
  config/studio.json, o container na VPS, o estado do Git em site/ e comparar docs/CATALOGO.md
  com o site publicado para listar pendências de atualização.
  Use quando o usuário invocar /status-site ou pedir o status do site.
---

# /status-site — Rotina do Agente de Engenharia Web (Estação 2)

> **Escopo:** Estação 2 — Engenharia Web & Infra (`AGENTS.md`). Nunca misturar com produção 3D (Estação 1), distribuição social (Estação 3) nem monetização (Estação 4).
> **Skills extras:** use `/cardapio` para ver skills opcionais de web, performance e acessibilidade.

## Passos Obrigatórios ao Executar `/status-site`

1. **Ler Configuração, Estado Local & Catálogo:**
   - `config/studio.json` (seção `web`: domínio, URL, repo Git, host VPS, container, diretórios protegidos e `secrets_refs.ssh_key_path`)
   - `site/DESIGN.md`
   - `docs/CATALOGO.md` (episódios publicados/agendados e canais oficiais)
   - `docs/APRENDIZADOS.md`
   - `site/app.js` e `site/index.html` (episódios e links atualmente publicados no site)
2. **Auditar Git (`paths.site_dir` — Histórico & Rollback):**
   - Conferir branch atual, `git -C site status -sb` e último commit local vs. `origin/main` (`web.repo_url`).
   - Confirmar que não há alterações soltas sem commit ou divergência com `origin/main`.
3. **Auditar Produção Ao Vivo & VPS (`web.vps_host`):**
   - Validar `HTTP 200 OK` em `web.url`.
   - Verificar saúde do container isolado `web.vps_container_name` via SSH (somente leitura; nunca tocar nos diretórios listados em `web.vps_protected_dirs` e nunca exibir segredos).
4. **Detectar Pendências (Catálogo → Site):**
   - Comparar episódios já `NO AR` (`docs/CATALOGO.md`) e canais oficiais (`docs/MARCA.md`) com o que está publicado em `site/app.js` e `site/index.html`.
   - Listar qualquer episódio estreado, thumbnail, item ou link que precise entrar no site.
   - **Regra Inviolável:** não iniciar alterações fora da esteira Matt Pocock (`grill-me` → `to-spec` → `to-tickets` → `implement`/`tdd` → `code-review` → merge aprovado em branch dedicada); sair da esteira só com pedido expresso do usuário.
5. **Entregar Painel BLUF:**
   - Responder com uma tabela enxuta: **Produção (`web.domain`)** | **Container VPS** | **Git (`site/`)** | **Pendências Catálogo → Site** | **Próxima Ação**.
