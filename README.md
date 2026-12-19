# EsteiraVideo — Agência de Conteúdo Multi-Agente (Estações 0 a 4)

Arquitetura reutilizável para operar uma agência completa de criação de conteúdo animado 3D, web, distribuição multicanal e monetização usando agentes especializados em janelas de contexto isoladas.

## Arquitetura da Agência

```mermaid
flowchart TD
    E0["Estação 0 — Agente Orquestrador<br/>/orquestrador • /sincronizar-chats • /revisao-externa • /publicar-esteira"]
    C["/cardapio — Catálogo Dinâmico de Skills<br/>docs/cardapio_skills.json"]
    B["Segundo Cérebro (3 Camadas)<br/>MAPA_CEREBRO.md • APRENDIZADOS.md • DECISOES_ADR.md • EXPERIMENTOS.tsv • Graphify"]

    E1["Estação 1 — Produção Audiovisual<br/>/nova-saga • /novo-episodio • /produzir-ep • /status-producao"]
    E2["Estação 2 — Engenharia Web & Infra<br/>/status-site • /site-deploy"]
    E3["Estação 3 — Distribuição & Redes<br/>/status-rotina • /distribuir"]
    E4["Estação 4 — Negócios & Monetização<br/>/status-negocios • /monetizar"]

    E0 <--> B
    E0 --> C
    E0 --> E1 & E2 & E3 & E4
    E1 -->|Episódio 16:9 + Teasers 9:16 + Thumb| E3
    E3 -->|Links públicos no CATALOGO.md| E2
    E3 -->|Métricas diárias + Comparativo| E4
    E4 -->|Especificações de produtos/CTAs| E1 & E2 & E3
```

> **Mapa Interativo Detalhado (Archify):** abra `docs/arquitetura_agencia.html` no navegador para explorar nós, camadas, artefatos e jornada ponta a ponta com zoom, busca e rastreamento de conexões.

## Comece em 10 Minutos (Monte sua Própria Instância)

1. Clone este repositório no seu workspace.
2. Copie `config/studio.example.json` para `config/studio.json` (já está no `.gitignore`) e preencha os parâmetros do seu estúdio.
   - **Segurança:** nunca coloque senhas, API keys ou tokens em `config/studio.json`. Mantenha credenciais em arquivos locais gitignored (`chaves.env`, tokens OAuth, chave SSH).
3. Copie os templates de `docs/templates/` para `docs/` e `estrategia/`.
4. Instale a skill global de produção 3D copiando `skills-globais/novel-series-studio/` para o diretório de skills globais do seu agente.
5. Abra um chat dedicado por Estação e execute `/orquestrador` ou `/cardapio`.

## Segurança & Exportação Limpa
- `scripts/publicar_motor.py` exporta apenas arquivos da Lista Branca e bloqueia automaticamente qualquer vazamento de segredos ou dados privados via Scanner DLP.
