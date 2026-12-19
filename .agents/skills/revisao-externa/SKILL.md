---
name: revisao-externa
description: >-
  Executa validação externa independente (Cross-Model Peer Review) da arquitetura e esteira da agência.
  Gera um prompt crítico sanitizado para outro modelo/provedor (Claude, Muse, GPT) e, ao receber o parecer,
  realiza curadoria técnica (ADOTAR / ADAPTAR / REJEITAR) registrando decisões em docs/DECISOES_ADR.md.
  Use quando o usuário invocar /revisao-externa ou trouxer um relatório de outra IA para curadoria.
---

# /revisao-externa — Validação Externa Independente (Cross-Model Peer Review)

> **Princípio:** nenhum agente deve ser o único revisor da própria arquitetura. Esta skill cria um ciclo estruturado de auditoria por um modelo de outro provedor (ex.: Claude, Muse, GPT) com curadoria crítica rigorosa na volta.

## Modo A — Gerar Prompt de Auditoria Externa (Quando o usuário pede revisão)

1. **Coletar Contexto Enxuto (Sanitizado):**
   - Leia `AGENTS.md`, `docs/MAPA_CEREBRO.md`, `docs/DECISOES_ADR.md`, `docs/cardapio_skills.json` e `estrategia/EXPERIMENTOS.tsv`.
   - **Trava de Segurança (DLP):** remova 100% de IPs, tokens, credenciais, caminhos locais pessoais (`C:\Users\...`) e dados confidenciais antes de montar o dossiê.
2. **Escrever Prompt Anti-Viés (Red Team):**
   - Entregue um bloco pronto para copiar e colar na IA externa contendo:
     1. **Papel:** Arquiteto Sênior de Sistemas Multi-Agente fazendo *Red Team* impiedoso (sem elogios).
     2. **Resumo fiel da arquitetura atual** (Estações 0–4, Motor vs. Instância, Segundo Cérebro em 3 camadas, `/cardapio`, métricas reais).
     3. **Foco da auditoria (5 perguntas de ataque):**
        - Onde há risco de acoplamento oculto, excesso de complexidade (*over-engineering*) ou perda de contexto?
        - Onde estamos gastando tokens sem retorno proporcional?
        - Quais falhas operacionais surgirão quando escalarmos de 1 para 5 sagas/projetos simultâneos?
        - O que simplificar ou remover imediatamente?
        - Que padrão moderno de engenharia de agentes está faltando?
     4. **Formato de saída exigido da IA externa:** lista numerada com `[Severidade: ALTA/MÉDIA/BAIXA]`, `Problema`, `Custo se ignorado` e `Proposta concreta`.

## Modo B — Curadoria do Relatório Externo (Quando o usuário cola o parecer recebido)

1. **Avaliação Pelo Mérito Técnico (Zero Concordância Automática):**
   - Analise cada ponto trazido pelo modelo externo contra a realidade operacional da agência (custo de manutenção, hardware/limites reais, estágio atual do negócio).
2. **Tabela de Curadoria Obrigatória:**
   - Entregue tabela com colunas: **#** | **Ponto da IA Externa** | **Veredito (`ADOTAR` / `ADAPTAR` / `REJEITAR`)** | **Justificativa Técnica & Custo** | **Arquivo / Ação**.
3. **Execução Pós-Aprovação:**
   - Pergunte ao criador quais itens `ADOTAR`/`ADAPTAR` deseja aprovar.
   - Após aprovação, registre um novo bloco em `docs/DECISOES_ADR.md` (incluindo os itens rejeitados e por quê, para não rediscutir o mesmo tema no futuro) e aplique as melhorias nas skills/documentos.
