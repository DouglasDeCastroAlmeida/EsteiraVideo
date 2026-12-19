---
name: publicar-esteira
description: >-
  Exporta e sincroniza o Motor Agnóstico da agência (Estações 0–4, AGENTS.md, templates, cardápio,
  scripts genéricos e novel-series-studio) para o repositório GitHub configurado em config/studio.json
  com Lista Branca e Scanner Anti-Vazamento (DLP) obrigatório.
  Use quando o usuário invocar /publicar-esteira ou pedir para atualizar o repositório da arquitetura no GitHub.
---

# /publicar-esteira — Publicação Segura do Motor da Agência no GitHub (Estação 0)

> **Regra Inviolável:** o repositório do Motor no GitHub **nunca** pode conter `config/studio.json`, senhas, API keys, tokens, IPs de VPS, domínios privados, IDs de canais ou memória de negócio da instância local.

## Procedimento Obrigatório

1. **Dry-Run & Scanner Anti-Vazamento (Obrigatório):**
   Execute sempre em modo de simulação/auditoria primeiro:
   ```powershell
   python scripts/publicar_motor.py --dry-run
   ```
   - O script copia apenas os arquivos da **Lista Branca do Motor** para o staging (`engine_repo.local_staging_dir`).
   - Em seguida roda o **Scanner DLP** verificando:
     - Padrões de credenciais (Google API keys, tokens GitHub, chaves OpenAI/Anthropic, tokens Meta, blocos de chave privada PEM e tokens OAuth).
     - Todos os termos proibidos declarados em `config/studio.json -> engine_repo.dlp_forbidden_terms` (IP da VPS, domínio, canal, personagens, caminho local).
   - **Bloqueio Automático:** se o scanner encontrar **1 único alerta**, a publicação é **ABORTADA** com a lista exata de arquivo e linha para correção.
2. **Inspeção do Diff & Aprovação Humana (Human-in-the-Loop):**
   - Rode `python scripts/publicar_motor.py --stage` (sem push) e exiba `git status -sb` + resumo do `git diff --stat`.
   - Peça confirmação explícita do usuário antes de executar `commit` e `push`.
3. **Commit & Push Controlado:**
   - Após aprovação, execute:
     ```powershell
     python scripts/publicar_motor.py --push --message "<mensagem clara do commit>"
     ```
   - Confirme hash do commit publicado e URL do repositório.
