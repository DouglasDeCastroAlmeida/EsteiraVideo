# Bíblia da Série, Prevenção de Erros e Guardrails

## 1. Guardrail — Soberania da Bíblia do Projeto
- A Bíblia (`biblia_da_serie.md`) é a **Fonte Única da Verdade** de qualquer série.
- **Proibido** alterar, improvisar ou substituir voz de personagem, grafia de nome, paleta ou estilo visual durante edições/correções.
- Se o criador solicitar uma mudança de definição (ex.: novo Guardião de um episódio ou troca de voz oficial), **edite primeiro `biblia_da_serie.md`** e só então execute os scripts em conformidade.

---

## 2. Template Mínimo de `biblia_da_serie.md`

```markdown
# BÍBLIA DA SÉRIE — <NOME DA SÉRIE>

## 1. Identidade
- **Canal / Público:** <Nome do canal> | <Faixa etária / Tela Segura>
- **Estilo Visual:** 3D Cinematográfico calmo (low-stimulation), 16:9, 24fps.
- **Duração Alvo:** 3m30s a 5m por episódio.

## 2. Referências Visuais Fixas (Face-Locking)
- **Protagonista:** `assets/refs/protagonista.jpg`
- **Antagonista:** `assets/refs/antagonista.jpg`

## 3. Elenco Oficial de Vozes (Gemini TTS — Imutável sem atualização prévia aqui)
| Personagem | Voz Oficial (Gemini TTS) | Direção de Estilo (`style`) |
| :--- | :--- | :--- |
| **Narradora** | `Aoede` | Voz feminina acolhedora, calma e expressiva em PT-BR. |
| **Protagonista** | `Puck` | Menino brasileiro de 9 anos, curioso, animado e corajoso em PT-BR. |
| **Antagonista** | `Fenrir` | Vilão cômico teatral, voz grave/rouca engraçada, sem assustar. |
| **Guardião Ep. 01** | `<Voz>` | <Direção> |
```

---

## 3. Checklist Anti-Erro (Antes de Gerar Imagens e Clipes 3D)
- **Zero marcas registradas nos prompts:** nunca escrever `Pixar`, `Disney`, `Ghibli` ou idades exatas de crianças em prompts de vídeo generativo; usar descrições estilísticas puras (`stylized 3D animated film style`, `youthful animated Brazilian character`).
- **Prevenção de física quebrada:**
  - Não mencionar `"mouth"` próximo a personagens que devem ficar calados.
  - Evitar mãos atravessando redes, vidros ou múltiplos objetos pequenos.
  - Discursos longos (`> 8s`) ou explicações funcionam melhor como **narração em off** sobre planos ilustrados (sem fala labial) do que em clipe generativo.
- **Grafia fonética controlada no Gemini TTS:** sempre usar acentuação explícita para nomes próprios (ex.: `Apoêna`, `Ibitú`) e nunca sobrescrever em lote falas atuadas de clipes com lip-sync funcionando.
- **Resiliência nas chamadas Gemini TTS (`gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts`):**
  - Usar `http_options={"api_version": "v1beta"}`.
  - Sempre executar cada chamada TTS em **subprocesso com hard timeout de `22–25s`** e retry automático alternando `gemini-3.8-flash-lite-tts` ↔ `gemini-3.8-flash-tts` (evita travamentos silenciosos de socket).

---

## 4. Regra Zero Remendo
| Tipo de Problema | Ação Correta | Proibido Fazer |
| :--- | :--- | :--- |
| Troca de voz em cena estática / sem close labial | Correção cirúrgica anti-drift via `[0:a]` direto do MP4 + voz oficial da Bíblia (`-c:v copy`). | Improvisar voz fora da Bíblia ou usar pitch-shift artificial sobre trilha mixada. |
| Travada/pulo na emenda de cartões | Alinhar apenas os cartões ao perfil do miolo (`High@L4.0`, `timescale 12288`) e usar `-f concat -c copy`. | Recodificar o miolo original à toa. |
| Glitch 3D, objeto sumindo, boca dessincronizada em close-up | Regerar apenas aquele clipe na origem (ou aceitar conscientemente se não houver créditos). | Aplicar máscara congelada, crop exagerado ou cortar início de fala. |
