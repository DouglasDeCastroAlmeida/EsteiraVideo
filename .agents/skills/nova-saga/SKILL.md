---
name: nova-saga
description: >-
  Cria uma nova saga no estúdio configurado em config/studio.json. Executa ideação socrática com grill-me,
  cria a estrutura em sagas/sagaXX_<nome>/, gera a Bíblia da Saga e registra a saga em docs/CATALOGO.md.
  Use quando o usuário invocar /nova-saga ou pedir para iniciar uma nova série/saga do canal.
---

# /nova-saga — Ideação e Bíblia de Nova Saga (Estação 1)

Siga estritamente o protocolo de `AGENTS.md` e as configurações de `config/studio.json`.
Use `/cardapio` se precisar de skills opcionais de direção de arte ou narrativa.

## Entradas Obrigatórias (ler antes de agir)
1. `config/studio.json`
2. `docs/MARCA.md`
3. `docs/CATALOGO.md`
4. `docs/APRENDIZADOS.md`

## Procedimento
1. **Ideação (`grill-me`):** ative a skill `grill-me` para refinar a ideia central, público, arco da temporada, personagens, valores educativos e aderência ao padrão editorial da marca (`studio.editorial_standard`). Não gere a Bíblia antes de resolver todas as decisões críticas.
2. **Estrutura de Pastas:** crie `<paths.sagas_dir>/sagaXX_<slug>/` com as subpastas `referencias_3d/` e `episodios/`.
3. **Bíblia da Saga:** crie `<paths.sagas_dir>/sagaXX_<slug>/biblia.md` contendo:
   - Identidade e arco da temporada
   - Elenco visual e referências 3D (*face-locking*)
   - Prompt mestre de estilo 3D (sem marcas de terceiros)
   - Tabela imutável de vozes Gemini TTS (Soberania da Bíblia)
   - Mapa de trilhas sonoras por clima emocional
4. **Registro:** adicione a nova saga em `docs/CATALOGO.md`.

## Checklist de Saída (Gate de Aprovação)
- [ ] `grill-me` concluído com premissas validadas pelo criador
- [ ] `<paths.sagas_dir>/sagaXX_<slug>/biblia.md` aprovada pelo criador
- [ ] `docs/CATALOGO.md` atualizado
