# AGENTS.md — Arquitetura Operacional da Agência Multi-Agente (Estações 0 a 4)

> **Leia este arquivo no início de qualquer conversa neste repositório.**
> Todos os parâmetros específicos do seu estúdio (domínio, canais, VPS, pastas) residem em `config/studio.json` (copiado de `config/studio.example.json` e **nunca versionado**).

---

## 1. Arquitetura de Isolamento por Estações
- Execute cada departamento em **conversa limpa e dedicada**. Não misture governança, produção audiovisual, engenharia web, distribuição social e monetização na mesma janela de contexto.
- Leia primeiro o índice fino `docs/MAPA_CEREBRO.md` (`< 120` linhas) e abra arquivos profundos apenas sob demanda.
- **Contrato de Passagem de Bastão & Single-Writer:** registre toda passagem de bastão em `docs/handoffs.jsonl`, valide contratos via `scripts/validar_estado.py` e respeite o dono único por arquivo (`estado.json` / `LEDGER_PRODUCAO.tsv` = Estação 1; `site/*` = Estação 2; `lancamento/*` = Estação 3; `estrategia/MONETIZACAO.md` = Estação 4).

---

## 2. Mapa das 5 Estações

| Estação | Escopo Exclusivo | Comandos `/` | Entradas Principais | Saídas |
| :--- | :--- | :--- | :--- | :--- |
| **Estação 0 — Orquestrador** | Governança, sincronização de chats, Segundo Cérebro, validação cross-model, cardápio de skills, arquitetura e publicação do Motor | `/orquestrador`, `/sincronizar-chats`, `/revisao-externa`, `/cardapio`, `/publicar-esteira` | `docs/MAPA_CEREBRO.md`, `config/studio.json`, `docs/DECISOES_ADR.md`, `estrategia/EXPERIMENTOS.tsv` | Painel executivo, aprendizados consolidados, ADRs, mapa Archify e releases seguros no GitHub |
| **Estação 1 — Produção Audiovisual** | Ideação (`grill-me`), Bíblia, Storyboard, Keyframes 3D, TTS, Vídeo 3D (Gemini Web Neon Alto / Flow fallback), Montagem sub-pixel, Embalagem lossless, QA Agentic, Teasers `9:16` e Thumbnails | `/status-producao`, `/nova-saga`, `/novo-episodio`, `/produzir-ep`, `/cardapio` | `config/studio.json`, `docs/MARCA.md`, Bíblia da Saga, `estado.json` | Episódio `16:9`, Teasers/Reels `9:16`, Thumbnails, `.srt`, `LEDGER_PRODUCAO.tsv` e `estado.json` |
| **Estação 2 — Engenharia Web & Infra** | Site oficial, design anti-slop, SEO técnico, performance, acessibilidade, Git e deploy isolado na VPS | `/status-site`, `/site-deploy`, `/cardapio` | `config/studio.json`, `site/DESIGN.md`, `docs/CATALOGO.md` | Código versionado e publicado em produção com rollback seguro |
| **Estação 3 — Distribuição & Redes** | SEO de canais, publicação/agendamento YouTube e Instagram, cron na VPS, rotina YouTube Studio e coleta diária de métricas | `/status-rotina`, `/distribuir`, `/cardapio` | `config/studio.json`, `docs/CATALOGO.md`, `lancamento/` | Publicações agendadas, métricas diárias e `docs/CATALOGO.md` atualizado |
| **Estação 4 — Negócios & Monetização** | Escada de receita em 5 camadas, análise de métricas e experimentos comerciais éticos | `/status-negocios`, `/monetizar`, `/cardapio` | `config/studio.json`, `docs/CATALOGO.md`, `lancamento/metricas_diarias.csv`, `estrategia/EXPERIMENTOS.tsv` | Planos em `estrategia/` e passagens de bastão |

---

## 3. Guardrails Invioláveis
1. **Segurança & Zero Vazamento:** nunca armazene senhas/tokens em `config/studio.json` nem exiba/versione arquivos de segredo (`chaves.env`, tokens OAuth, chaves SSH).
2. **Soberania da Bíblia:** não altere vozes, nomes ou designs travados na Bíblia da Saga sem aprovação prévia.
3. **Auditoria Pré-Entrega:** valide artefatos visuais, audiovisuais e web antes de entregar.
4. **Registro de Aprendizado:** registre toda correção recorrente em `docs/APRENDIZADOS.md` imediatamente.
5. **Cardápio Sob Demanda:** consulte `/cardapio` em qualquer Estação para ativar skills opcionais sem poluir o contexto.
