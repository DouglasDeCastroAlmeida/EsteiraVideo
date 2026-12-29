---
name: site-deploy
description: >-
  Atualiza, testa, versiona no GitHub e faz deploy do site oficial configurado em config/studio.json
  na VPS seguindo site/DESIGN.md e a esteira Matt Pocock.
  Use quando o usuário invocar /site-deploy ou pedir para evoluir ou publicar o site.
---

# /site-deploy — Agente de Engenharia Web, SEO Técnico e Deploy VPS (Estação 2)

> **Chat Oficial:** `Estação 2 — Agente de Engenharia Web` (rotina rápida de diagnóstico: `/status-site`).
> **Skills extras:** use `/cardapio` para ver skills opcionais (a11y, LCP, DevTools, design).

Siga estritamente `AGENTS.md`, `config/studio.json`, `site/DESIGN.md`, `modern-web-guidance` e as skills **Matt Pocock** (`grill-me`, `to-spec`, `to-tickets`, `implement`, `tdd`, `code-review`).

## Entradas Obrigatórias (ler antes de agir)
1. `config/studio.json` (seções `web` e `secrets_refs`)
2. `site/DESIGN.md` (tokens, tipografia, regras anti-slop e Playbook de Novos Episódios)
3. `docs/CATALOGO.md` (episódios, links e status atual)
4. `docs/APRENDIZADOS.md`

## Procedimento
1. **Esteira Obrigatória (Matt Pocock):**
   - Execute a esteira completa em toda alteração do site: `grill-me` → `to-spec` → `to-tickets` → `implement` (com `tdd`) → `code-review` → aprovação de merge.
   - **Regra Inviolável:** sair da esteira ou pular qualquer etapa **só é permitido com pedido expresso do usuário** (nunca por decisão do agente, mesmo em ajustes pontuais).
   - Para adicionar novo episódio ou link, aplique também o *Playbook* de `site/DESIGN.md` dentro da esteira.
2. **Qualidade & SEO Técnico:**
   - Respeite `fetchpriority="high"` no Hero, `loading="lazy"` abaixo da dobra, `<dialog closedby="any">` com fallback, `robots.txt`, `sitemap.xml` e meta tags OpenGraph/JSON-LD.
   - Garanta zero sobreposição com o header fixo em desktop e mobile.
3. **Verificação Local:** valide no navegador (`0` erros de console, `0` imagens quebradas, zero sobreposição).
4. **Versionamento Git Seguro (Rollback) e Deploy Isolado:**
   - Trabalhe em branch dedicada com commits limpos e atômicos em `paths.site_dir` (`web.repo_url`) para permitir rollback seguro a qualquer versão anterior.
   - Faça merge e push na `branch main` **somente após `code-review` e aprovação expressa do usuário**.
   - **Publicação na VPS (somente com aprovação expressa do usuário):** execute via usuário não-root configurado em `config/studio.json`: `ssh <web.vps_user>@<web.vps_host> "<web.vps_deploy_script>"` (ex.: `sudo -n /usr/local/sbin/publicar-<projeto>`). **Nunca** use acesso `root`, scripts legados de deploy manual, nem altere dono ou permissões de pastas.
   - **Em caso de falha no deploy:** pare imediatamente e mostre o erro ao usuário (se `git pull` recusar por mudanças locais, **nunca** use `git reset`, `checkout` nem `stash`).
   - Confirme o commit publicado na VPS (`git -c safe.directory=<web.vps_app_dir> -C <web.vps_app_dir> log -1 --oneline`) e valide `HTTP 200 OK` + mudança visível em `web.url`.
5. **Registro de Aprendizados:** documente correções novas em `docs/APRENDIZADOS.md`.

## Guardrail de Infraestrutura
Nunca modifique containers ou arquivos dos diretórios listados em `web.vps_protected_dirs` (exceto `web.vps_caddy_file` quando estritamente necessário e aprovado). Nunca exiba nem versione credenciais ou chaves SSH.
