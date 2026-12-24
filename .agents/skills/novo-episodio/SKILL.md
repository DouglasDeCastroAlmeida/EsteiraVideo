---
name: novo-episodio
description: >-
  Inicia um novo episódio de uma saga do estúdio. Cria a estrutura de pastas,
  inicializa o estado.json a partir do template oficial e produz o roteiro e storyboard blindado (Gate 1).
  Use quando o usuário invocar /novo-episodio ou pedir para começar um novo capítulo.
---

# /novo-episodio — Estrutura, Roteiro e Storyboard (Gate 1 — Estação 1)

Siga estritamente `AGENTS.md`, `config/studio.json` e a skill `novel-series-studio`.

## Entradas Obrigatórias (ler antes de agir)
1. `config/studio.json`
2. `docs/MARCA.md`
3. `docs/APRENDIZADOS.md`
4. `docs/CATALOGO.md`
5. `docs/estado_episodio.template.json`
6. Bíblia da saga ativa (`biblia_da_serie.md` ou `<paths.sagas_dir>/sagaXX/biblia.md`)

## Procedimento
1. **Scaffold do Episódio:** crie a pasta do episódio com subpastas `imagens/`, `audios_hq/` e `clipes_flow/`.
2. **Máquina de Estado:** copie `docs/estado_episodio.template.json` para `<pasta_ep>/estado.json` e preencha os metadados do episódio.
3. **Roteiro & Storyboard Blindado:** gere `storyboard_<slug>.md` dentro da pasta do episódio seguindo todas as regras de `novel-series-studio` e `docs/APRENDIZADOS.md`:
   - Separe `[NARRAÇÃO EM OFF]` (planos sem fala labial) de `[DIÁLOGO EM CENA]` (1 falante por cena, 10–14 palavras).
   - **Roteiro Enxuto, Arco Variado & Cadeia Causal Única:** corte `20–30%` de narração redundante (*se a imagem mostra, a narração cala ou adiciona dado novo*), varie a estrutura dramática entre episódios, use biblioteca variada de enquadramentos e declare explicitamente no topo do Gate 1 a cadeia **`Problema Único → Por que a Solução o resolve diretamente → Prova Visual`** (proibido empilhar 2 problemas concorrentes ou deixar o vínculo problema→solução implícito).
   - **Continuidade Blindada:** inclua estado exato dos elementos/artefatos de continuidade cena a cena conforme a Bíblia, escala oficial travada do elenco e conferência obrigatória de ambientação, personagens e tema contra o material-base e `docs/CATALOGO.md`.
   - Inclua **Blindagem Vocal Explícita** (gênero + idade + timbre + exclusão) em todos os prompts de vídeo (Gemini Web Neon Alto / Google Flow fallback).
   - Inclua continuidade visual de objetos/personagens entre cenas.
   - Defina a pergunta oficial do End Card conforme `docs/MARCA.md`.
4. **Atualização de Estado:** atualize `01_ideacao_grill` e `02_biblia_e_storyboard` no `estado.json` e apresente o **Gate 1** para aprovação do criador.

## Checklist de Saída (Gate 1)
- [ ] `estado.json` criado e preenchido
- [ ] Vozes 100% conformes à Bíblia da Saga
- [ ] Prompts de vídeo (Gemini Web Neon Alto / Flow fallback) com blindagem vocal e zero texto na tela
- [ ] Aprovação explícita do criador antes de gerar mídia
