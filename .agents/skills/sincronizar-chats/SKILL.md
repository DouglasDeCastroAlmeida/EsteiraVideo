---
name: sincronizar-chats
description: >-
  Percorre as conversas recentes das Estações 1 a 4 e os arquivos de estado/aprendizados do workspace
  para consolidar o que cada agente fez, extrair aprendizados não registrados e atualizar o Segundo Cérebro.
  Use quando o usuário invocar /sincronizar-chats ou pedir para varrer os outros chats.
---

# /sincronizar-chats — Coleta de Chats & Consolidação de Aprendizados (Estação 0)

> **Objetivo:** dar à Estação 0 visão real do que aconteceu nos chats isolados das Estações 1–4 sem estourar a janela de contexto.

## Procedimento em 2 Camadas (Universal + Local Antigravity)

### 1. Validar Contratos & Ler Hand-offs Tipados (Fonte Primária — ADR-007)
Execute primeiro o validador de estado e leia `docs/handoffs.jsonl` (eventos tipados entre Estações):

```powershell
python scripts/validar_estado.py
python scripts/coletar_chats.py
```

- **Fonte Primária (Universal):** `docs/handoffs.jsonl`, arquivos `.md`/`.json`/`.tsv` modificados e saída de `scripts/validar_estado.py`.
- **Auditoria Complementar Local (Antigravity):** `scripts/coletar_chats.py` consulta `ConversationService/ListConversations` e lê apenas o *delta* das mensagens (`USER_INPUT` + `PLANNER_RESPONSE`) dos chats irmãos para capturar aprendizados implícitos não registrados em `docs/handoffs.jsonl`.

### 2. Análise & Curadoria pela Estação 0
Com o relatório enxuto gerado pelo script, avalie:
1. **O que cada Estação (1–4) entregou** desde o último sync.
2. **Aprendizados implícitos ou correções do criador** que apareceram nos chats mas ainda **não** estão em `docs/APRENDIZADOS.md` nem nos `SKILL.md`.
3. **Experimentos novos** que merecem linha em `estrategia/EXPERIMENTOS.tsv`.
4. **Conflitos ou desvios** entre o que foi feito num chat e as regras de `AGENTS.md` / `docs/DECISOES_ADR.md`.

### 3. Entrega BLUF & Atualização Controlada
- Apresente uma tabela: **Estação / Chat** | **O que fez** | **Aprendizado detectado** | **Ação proposta** (`CONSOLIDAR` / `PROMOVER PARA SKILL` / `IGNORAR`).
- Aplique em `docs/APRENDIZADOS.md` e `docs/MAPA_CEREBRO.md` somente os aprendizados relevantes (evitando inflar com ruído pontual).
- Atualize o cursor (`python scripts/coletar_chats.py --commit-cursor`) ao concluir a consolidação.
