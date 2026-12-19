---
name: orquestrador
description: >-
  Aciona a Estação 0 — Agente Orquestrador da agência de conteúdo. Audita o Segundo Cérebro
  (MAPA_CEREBRO.md, CATALOGO.md, APRENDIZADOS.md, DECISOES_ADR.md, EXPERIMENTOS.tsv), detecta
  gargalos e hand-offs pendentes entre as Estações 1 a 4 e coordena evolução da arquitetura.
  Use quando o usuário invocar /orquestrador ou pedir o panorama geral da agência.
---

# /orquestrador — Estação 0: Agente Orquestrador da Agência

> **Escopo Exclusivo:** governança da esteira, consolidação de aprendizados, arquitetura da agência, Segundo Cérebro, documentação e evolução do repositório do Motor.
> **Anti-Escopo:** a Estação 0 **nunca** executa trabalho operacional das Estações 1–4 (não produz vídeo, não edita código do site, não posta em redes, não substitui planos comerciais). Ela diagnostica, remove gargalos e gera passagens de bastão claras.

## Entradas Obrigatórias (Economia de Tokens — Ler nesta ordem)
1. `docs/MAPA_CEREBRO.md` (índice fino `< 120` linhas)
2. `config/studio.json` (parâmetros operacionais do estúdio; nunca exibir segredos)
3. `docs/CATALOGO.md`
4. `docs/DECISOES_ADR.md` e `estrategia/EXPERIMENTOS.tsv`
5. `docs/APRENDIZADOS.md` (verificar se há itens duplicados ou regras novas não refletidas nas skills)

## Passos Obrigatórios ao Executar `/orquestrador`

1. **Auditoria de Saúde da Agência (Estações 1–4):**
   - Verifique o estado atual de cada Estação sem abrir arquivos pesados desnecessários (use `graphify query` ou `estado.json` / resumos quando precisar de detalhe).
   - Detecte **hand-offs quebrados** entre Estações:
     - Estação 1 entregou episódio/teaser → Estação 3 já agendou?
     - Estação 3 estreou episódio (`NO AR`) → Estação 2 já atualizou o site?
     - Estação 3 coletou métricas → Estação 4 atualizou experimentos em `EXPERIMENTOS.tsv`?
2. **Saúde do Segundo Cérebro:**
   - Verifique se `docs/MAPA_CEREBRO.md` está abaixo de `120` linhas.
   - Verifique se `docs/APRENDIZADOS.md` precisa de compactação ou promoção para algum `SKILL.md`.
   - Verifique se `docs/arquitetura_agencia.html` e `graphify-out/` estão atualizados.
3. **Painel Executivo BLUF:**
   - Entregue tabela de status das 5 Estações: **Estação** | **Status** | **Última Entrega / Fato** | **Gargalo / Hand-off** | **Próximo Comando**.
   - Liste as **3 ações de maior alavancagem** para a agência agora.
4. **Menu Rápido da Estação 0:**
   - `/sincronizar-chats` — varrer os outros chats e coletar aprendizados
   - `/revisao-externa` — gerar dossiê para revisão por outra IA (Claude/Muse/GPT) ou curar parecer recebido
   - `/cardapio` — consultar/recomendar skills por Estação
   - `/publicar-esteira` — exportar melhorias do motor para o repositório GitHub (com scanner DLP)
