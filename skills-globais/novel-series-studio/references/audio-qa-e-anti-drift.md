# Auditoria de Qualidade (16 Itens) e Correção Cirúrgica Anti-Drift

## 1. Taxonomia dos 16 Principais Erros em Vídeos Gerados por IA
Use esta checklist em toda revisão final (já embutida em `scripts/analisar_video_agentic.py`):

1. **Consistência Vocal & Áudio:**
   - *Voice Drift* (mesmo personagem mudando gênero/timbre/pitch `F0` entre cenas).
   - Dessincronização labial (boca congelada falando, personagem errado mexendo a boca, *teeth morphing*).
   - Deriva de sincronia (*Sync Offset / Audio Drift*) ou fala iniciando na tela preta.
   - Cortes abruptos de palavra/suspiro ou saltos de volume (`LUFS`).
   - Mudança brusca de ambiente/eco entre cenas Flow e TTS.
2. **Identidade & Continuidade:**
   - *Identity Drift* (rosto/roupa mudando entre takes).
   - Falha de permanência de objetos (adereço some no ar ou colar muda de cor).
   - Erro de continuidade temporal (elemento futuro aparece antes da narração).
   - Quebra brusca de iluminação/cor entre takes da mesma cena.
3. **Física & Anatomia:**
   - Anatomia derretendo (dedos/mãos fundindo, *clipping*).
   - Violações de física (gravidade, líquidos, objetos rígidos dobrando).
   - Degradação nos últimos `0.5s` de clipes generativos.
4. **Estabilidade Temporal & Transições:**
   - Cintilação de bordas/texturas (*Temporal Flicker*).
   - Pulos, travadas ou quadros pretos/brancos anômalos nas emendas (`00:04` e últimos `8s`).
5. **Texto & Cartões:**
   - Texto distorcido (*Gibberish Text*) em placas/objetos.
   - Desalinhamento ou corte em zonas seguras de Title/End Cards.

---

## 2. Protocolo de Auditoria em 2 Camadas (Obrigatório Antes do Gate 3)

### Camada A — Auditoria Integral de Elenco (`scripts/auditar_elenco_audio.py`)
```powershell
python scripts/auditar_elenco_audio.py "<caminho_episodio.mp4>" "<NomeGuardiao>"
```
- Extrai 100% das falas do episódio em ordem cronológica.
- Mede via **FFmpeg** para cada fala: `LUFS` (`ebur128`), `F0` mediano (pitch em Hz) e energia de **Graves (`80–280 Hz`)**.
- **Sinal vermelho de *Voice Drift*:** diferença `> 60–80 Hz` no `F0` ou `> 5 dB` na banda de graves entre falas do mesmo personagem (típico de mistura Flow vs. TTS).

### Camada B — Auditoria Audiovisual (`scripts/analisar_video_agentic.py`)
```powershell
python scripts/analisar_video_agentic.py "<caminho_episodio.mp4>"
```
- Usa **`gemini-4-neon`** como modelo padrão oficial na Gemini Interactions API.
- Seleção automática de modo por duração:
  - **Clipes curtos (`<= 20s`, ex.: clipes Flow de `8s`):** modo `static` com `fps=4` (alta precisão para lip-sync e resposta rápida).
  - **Episódios completos (`> 20s`):** `processing="agentic"` (navegação inteligente da linha do tempo).
- Sempre rodar **um vídeo por vez** (ou no máximo `2` em paralelo) para evitar latência na API.

---

## 3. Correção Cirúrgica de Áudio (Regra Anti-Drift — Desvio `<= ±0.05s`)

Quando for necessário re-dublar trechos isolados (cenas estáticas ou sem close labial):

1. **Backup obrigatório:** salvar cópia do episódio embalado em `youtube2/<ep>_embalado_backup_voz_original.mp4` e gerar a correção em um arquivo `v2` separado para aprovação antes de promover.
2. **Mapear milissegundos exatos:** medir envelope RMS (`0.15–0.20s`) e transcrever palavra por palavra a janela no original antes de gerar o TTS.
3. **Limpar e normalizar a nova fala (voz oficial da Bíblia):**
   - `silenceremove` nas pontas (`-45 dB`) → `atempo` leve (`<= 1.16`, só se exceder o limite) → `highpass=f=100` → `loudnorm=I=-16.5:TP=-1.8:LRA=7`.
   - Mixar com cama musical suave (`volume=0.055`, fade-in/out `0.10s`) na duração exata da janela.
4. **Regra Anti-Drift (CRÍTICO):**
   - **NUNCA** fatiar e remontar o áudio principal com `concat`.
   - **NUNCA** extrair o áudio principal para `.wav` intermediário para depois re-muxar com `-map 0:v:0 -map 1:a:0` (perde timestamps/edit lists do container MP4 e gera drift de `0.20s+` no final!).
   - **SEMPRE** ler `[0:a]` **diretamente do MP4** com `aresample=async=1:first_pts=0`:
     ```text
     [0:a]aresample=async=1:first_pts=0,volume='<expr_rampa_60ms>':eval=frame[base];
     [1:a]adelay=<t_ms>|<t_ms>[a1];
     [base][a1]amix=inputs=2:duration=first:normalize=0[out]
     ```
   - Mapear `-map 0:v:0 -map [out] -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart`.
5. **Prova obrigatória antes de entregar:**
   - Correlação cruzada `original` vs. `v2` em grade de `50ms` em 3 pontos (início, meio e últimos 20s) → exigir desvio `<= ±0.05s`.
   - Audição automatizada de todos os trechos alterados confirmando integridade, gênero/timbre correto e zero cortes.
