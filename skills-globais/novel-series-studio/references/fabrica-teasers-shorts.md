# Fábrica de Teasers e Shorts (`9:16` para Celular)

Receita validada para transformar qualquer episódio `16:9` em **Teasers de Trailer (`22–28s`)** de alta retenção no YouTube Shorts, Instagram Reels e TikTok.

---

## 1. Regras Invioláveis de Teasers `9:16`
1. **Gate de Seleção de Cortes:** antes de renderizar o primeiro Short/Teaser de uma série, propor 3 ângulos de montagem (ex.: *Ideia Empreendedora*, *Superação & Vitória*, *Teaser de Novela*) para aprovação.
2. **Regra Zero Boca Muda:** em teasers conduzidos por locução em off da Narradora (`Aoede`), usar **exclusivamente planos sem fala labial** (planos narrados, paisagens, ação ou expressões com boca fechada). Nunca colocar personagem mexendo a boca no mudo sob a narração.
3. **Trilha Única Contínua:** nunca colar 4 pedaços de cenas com músicas diferentes. Usar **uma única trilha musical envolvente** do segundo `0.0` até o final do CTA com `sidechaincompress` (*auto-ducking*, `threshold=0.03:ratio=5:attack=40:release=350`) e masterização **`-16 LUFS`**.
4. **Legendas 100% Verbatim:** a legenda na tela deve ser **exatamente palavra por palavra** igual ao que a locutora fala (nunca resumir ou parafrasear). Usar `\N` maiúsculo no ASS para quebras de linha.
5. **Tela Cheia para Celular + Zonas Seguras:**
   - Resolução `1080x1920` (`9:16`, `24fps`), preenchendo 100% da tela (`crop=608:1080:<x_expr>:0,scale=1080:1920:flags=lanczos`) com pan horizontal suave calculado após inspecionar frames reais.
   - **Topo seguro:** selo discreto em `MarginV=150`.
   - **Legendas:** `Segoe UI`, `48–56px`, destaque dourado (`&H007ED3F4&`) na palavra-chave, `MarginV=360` (acima dos botões/descrição do YouTube Shorts/Reels), `MarginR=130` (afastado da coluna direita de ícones).

---

## 2. Passo a Passo de Produção (Template `scripts/gerar_teaser_9x16.py`)

1. **Mapear planos com `PySceneDetect`:**
   ```python
   from scenedetect import detect, ContentDetector
   scenes = detect("episodio.mp4", ContentDetector(threshold=27.0))
   ```
   Selecionar `6–8` planos limpos sem fala labial cobrindo o arco: *Mundo/Ameaça → Vilão → Dificuldade → Guardião Mágico → Ação/Equipe → Semente/Clímax* (sem entregar a solução!).
2. **Gerar 4 blocos curtos de locução (`Aoede`):**
   - Bloco 1: Cenário + ameaça.
   - Bloco 2: Obstáculo / tentativa difícil.
   - Bloco 3: Chegada do Guardião mágico.
   - Bloco 4: Pergunta em aberto (*cliffhanger*).
   - Limpar pontas com `silenceremove`, aplicar `atempo=1.06–1.08` (ritmo dinâmico de trailer) e `loudnorm=I=-15.5`.
3. **Sincronia matemática exata das legendas e planos:**
   - Calcular `janelas` diretamente da duração real de cada `.wav` limpo (`t_cur = 0.25`, `+0.30s` de respiro entre frases) — **nunca depender de chute de timestamp por LLM**.
4. **Montar vídeo `9:16` (FFmpeg) + CTA Final Animado (`3.6s` HyperFrames):**
   - Renderizar os planos em `1080x1920 @ 24fps` (`High@L4.0`, `timescale 12288`), queimar legendas ASS verbatim + fade-in/out.
   - Renderizar apenas o **CTA Final (`3.6s`)** no **HyperFrames** continuando a mesma trilha musical, alinhar perfil e juntar via `-f concat -c copy -movflags +faststart`.
5. **Auditoria obrigatória antes de entregar:**
   - Decodificação integral FFmpeg (`-v error -f null -` = `0` erros) + `ebur128` (`~-16 LUFS`).
   - Extrair e inspecionar visualmente snapshots das legendas e do CTA.
