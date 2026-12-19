---
name: status-negocios
description: >-
  Aciona o Agente de Negócios & Monetização (Estação 4) para auditar config/studio.json,
  docs/CATALOGO.md, métricas reais, experimentos em estrategia/EXPERIMENTOS.tsv e planos em
  estrategia/MONETIZACAO.md, entregando o painel BLUF das camadas de receita e próximas ações.
  Use quando o usuário invocar /status-negocios ou pedir o panorama de negócios e monetização.
---

# /status-negocios — Rotina do Agente de Negócios & Monetização (Estação 4)

> **Escopo:** Estação 4 — Negócios & Monetização (`AGENTS.md`). Nunca misturar com produção 3D (Estação 1), engenharia web/deploy (Estação 2) nem publicação/agendamento nas redes (Estação 3).
> **Skills extras:** use `/cardapio` para ver skills opcionais de pesquisa, análise e negócios.

## Passos Obrigatórios ao Executar `/status-negocios`

1. **Ler Configuração, Estado Institucional & Catálogo:**
   - `config/studio.json`
   - `docs/MARCA.md` (posicionamento editorial e canais oficiais)
   - `docs/CATALOGO.md` (episódios `NO AR`, agendados e ativos do estúdio)
   - `docs/APRENDIZADOS.md`
2. **Auditar Métricas Reais & Experimentos (Somente Leitura):**
   - `<paths.launch_dir>/comparativo_estrategia.md`
   - `<paths.launch_dir>/metricas_diarias.csv`
   - `paths.experiments_tsv` (`estrategia/EXPERIMENTOS.tsv` — padrão hipótese/métrica/`MANTER` ou `DESCARTAR`)
   - Identificar o estágio real de audiência e qualquer lacuna de dados (ex.: inscritos, horas assistidas, retenção média e CTR no YouTube Studio).
3. **Auditar Planos & Ativos Comerciais em `paths.strategy_dir`:**
   - Ler `<paths.strategy_dir>/MONETIZACAO.md` e quaisquer planos/especificações existentes.
   - Conferir o avanço das 5 camadas da escada de monetização:
     1. **Monetização de Plataforma (YouTube YPP / AdSense)**
     2. **Produtos Editoriais / Funil do Livro**
     3. **Materiais & Kits Educativos / Infoprodutos**
     4. **Comunidade / Clube de Assinatura**
     5. **Parcerias & Licenciamento Ético**
4. **Entregar Painel BLUF:**
   - Responder com uma tabela enxuta por camada: **Camada** | **Status** | **Métrica / Fato Real** | **Próxima Ação** | **Estação / Passagem de Bastão**.
   - Separar explicitamente fatos verificados de estimativas (`[HIPÓTESE]`).
   - Indicar claramente qual comando ou passagem de bastão executar em seguida (`/monetizar`, ou hand-off documentado para Estação 1, Estação 2 ou Estação 3).
