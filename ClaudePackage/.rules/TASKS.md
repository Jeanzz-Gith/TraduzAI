# TraduzAI — Backlog e Critérios de Aceite

## Epic 0: Fundação (Sprint 1) — ✅ CONCLUÍDO

**Objetivo:** Estruturar projeto com logging e configuração.

### Tarefas
- [x] Criar estrutura `traduzai/` conforme ARCHITECTURE.md
- [x] `main.py` + QApplication mínima
- [x] `config.py` — atalho ALT+Q, timeout popup 5s, paths models/
- [x] Logging em `data/traduzai.log`

**Aceite:** app inicia, log registra "TraduzAI iniciado"

---

## Epic 1: Bandeja (Sprint 2) — ✅ CONCLUÍDO

**Objetivo:** Ícone na bandeja com menu Abrir/Sair.

### Tarefas
- [x] QSystemTrayIcon na bandeja
- [x] Menu: Abrir, Sair
- [x] Abrir mostra/oculta janela principal
- [x] Sair encerra corretamente

**Aceite:** app roda em background, fecha pelo menu sem erros

---

## Epic 2: Seleção + Captura (Sprint 3) — 🔜 PRÓXIMO

**Objetivo:** Permitir ao usuário selecionar região e capturar screenshot.

### Tarefas
- [ ] `RegionSelector`: overlay fullscreen transparente
- [ ] Drag retângulo com feedback visual
- [ ] ESC cancela seleção
- [ ] `ScreenCapture`: screenshot da região via mss
- [ ] Salvar PNG temporário em `data/temp/`

**Aceite:** ALT+Q → selecionar região → PNG salvo com dimensões corretas

---

## Epic 3: OCR (Sprint 4)

**Objetivo:** Extrair texto de imagem com RapidOCR.

### Tarefas
- [ ] Integrar RapidOCR
- [ ] Pré-processamento: escala, contraste
- [ ] Suporte para legendas (branco em fundo escuro)
- [ ] Tratamento de falhas (imagem em branco, etc.)

**Aceite:** PNG de legenda Wuthering Waves → texto em inglês extraído corretamente

---

## Epic 4: Tradução (Sprint 5)

**Objetivo:** Traduzir inglês → português usando MarianMT.

### Tarefas
- [ ] Integrar MarianMT `Helsinki-NLP/opus-mt-en-pt`
- [ ] Script de download de modelos documentado
- [ ] Tradução em CPU (Ryzen 7 5800X)
- [ ] Tratamento de timeout (~5s máximo)
- [ ] Documentar latência esperada

**Aceite:** "Quest Accepted" → "Missão Aceita"

---

## Epic 5: Popup (Sprint 6)

**Objetivo:** Exibir tradução em popup estilizado.

### Tarefas
- [ ] Popup QSS tema cyberpunk
- [ ] Always-on-top sobre aplicações
- [ ] Posicionamento: canto inferior direito
- [ ] Auto-dismiss após 5s
- [ ] Clique fecha
- [ ] Não interfere com input do jogo

**Aceite:** Tradução visível, desaparece automaticamente

---

## Epic 6: Hotkey + Pipeline (Sprint 7)

**Objetivo:** Integrar pipeline completo.

### Tarefas
- [ ] HotkeyManager: registra ALT+Q globalmente
- [ ] Conectar: ALT+Q → selector → capture → OCR → tradução → popup
- [ ] Loading state: "Traduzindo..." ou spinner
- [ ] Tratamento de erros em cada etapa

**Aceite:** Fluxo completo funciona no desktop (teste básico)

---

## Epic 7: Teste Wuthering Waves (Sprint 8)

**Objetivo:** Validar em ambiente real do jogo.

### Tarefas
- [ ] Testar em modo janela
- [ ] Testar em modo borderless
- [ ] Documentar limitações fullscreen
- [ ] Ajustar RapidOCR para fonte do jogo
- [ ] Testar latência total (captura + OCR + tradução)

**Aceite:** MVP funciona como especificado em RULES.md

---

## V2 Backlog (Não implementar no MVP)

- [ ] Cache SQLite (evitar traduzir mesma frase múltiplas vezes)
- [ ] Overlay permanente on/off (CTRL+ALT+T)
- [ ] Monitoramento de região (capture automática de área definida)
- [ ] Aceleração AMD via ONNX Runtime + DirectML

---

## V3 Backlog (Futuro)

- [ ] NLLB multi-idioma (JP, CN, KR → PT)
- [ ] Detecção automática de caixas de diálogo
- [ ] Pré-processamento OCR por idioma
- [ ] Integração com dicionários offline

---

## Critério de teste MVP

Executar em Wuthering Waves:

1. Pressionar ALT+Q
2. Selecionar texto de diálogo (Em inglês: "Quest Accepted")
3. Soltar mouse
4. Popup aparece com tradução (Português: "Missão Aceita")
5. Popup desaparece após 5s
6. Jogo continua normalmente (sem freeze)

**Performance esperada:**
- Latência total: < 10 segundos
- Sem travamentos do jogo
- CPU Ryzen: 20-40% pico

