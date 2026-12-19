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

### 1. Executar o Coletor Determinístico (Delta por Cursor)
Execute o script de coleta para ler apenas o que mudou desde a última sincronização (`docs/.sync_cursor.json`):

```powershell
python scripts/coletar_chats.py
```

- **Camada Universal (qualquer IDE/usuário do template):** detecta arquivos `.md` e `.json` modificados no workspace (`docs/`, `episodios/`, `lancamento/`, `estrategia/`, `site/`, `.agents/skills/`).
- **Camada Antigravity Local:** consulta a API local `ConversationService/ListConversations` (usando `ANTIGRAVITY_LS_ADDRESS` e `ANTIGRAVITY_CSRF_TOKEN`) e extrai somente o *delta* das mensagens de usuário e resumos finais dos `transcript.jsonl` dos chats irmãos do mesmo projeto (ignorando subagentes e sem ler logs inteiros).
- Se o sandbox bloquear a chamada HTTP local ao `ConversationService`, execute o comando com fallback direto nos arquivos `transcript.jsonl` mais recentes ou peça aprovação única para a chamada local.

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
