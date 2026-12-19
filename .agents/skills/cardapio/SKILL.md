---
name: cardapio
description: >-
  Mostra o cardápio dinâmico de skills disponíveis por Estação (0 a 4) a partir de docs/cardapio_skills.json,
  verifica quais já estão instaladas no workspace ou globalmente e recomenda skills opcionais conforme a tarefa.
  Use em qualquer Estação quando o usuário invocar /cardapio ou perguntar quais skills usar ou instalar.
---

# /cardapio — Cardápio Dinâmico de Skills da Agência (Todas as Estações)

> **Princípio:** nenhuma Estação precisa manter todas as skills externas instaladas ao mesmo tempo. Instale apenas as `core` e ative `recomendada` ou `opcional` sob demanda.

## Procedimento ao Executar `/cardapio`

1. **Ler Catálogo:** abra `docs/cardapio_skills.json`.
2. **Detectar Contexto:**
   - Se o usuário especificar uma Estação (ex.: `/cardapio estacao-1` ou estiver num chat dedicado de uma Estação), filtre por aquela Estação.
   - Se o usuário pedir visão geral (`/cardapio`), mostre o resumo por Estação.
3. **Checar Instalação Real em Disco:**
   - Liste `.agents/skills/` (skills do workspace) e `~/.gemini/config/skills/` (skills globais) para marcar com precisão o status real: `INSTALADA` vs. `NÃO INSTALADA (SOB DEMANDA)`.
4. **Entregar Tabela BLUF:**
   - Colunas: **Skill** | **Tier (`core` / `recomendada` / `opcional`)** | **Status** | **Quando Usar** | **Origem / Instalação**.
5. **Recomendação Contextual:**
   - Se o usuário descreveu um problema específico junto com `/cardapio`, recomende no máximo **1 ou 2 skills** com o motivo técnico em 1 linha.
   - Se nenhuma skill do cardápio cobrir uma necessidade nova, sugira pesquisar novas skills/plugins (ou cadastrar no `docs/cardapio_skills.json` via Estação 0).
