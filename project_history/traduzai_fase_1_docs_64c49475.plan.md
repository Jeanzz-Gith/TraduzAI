---
name: TraduzAI Fase 1 Docs
overview: "Fase 1 (100% Plan Mode): estruturar a pasta `.rules/` do TraduzAI a partir do [RULES.md](c:\\Users\\haiku\\OneDrive\\Documentos\\TraduzAI\\RULES.md) existente, congelar arquitetura MVP manual (ALT+Q) para Wuthering Waves, e mapear riscos — especialmente tradução local em GPU AMD no Windows."
todos:
  - id: create-rules-folder
    content: Criar TraduzAI/.rules/ e mover/refatorar RULES.md monolítico em documento normativo enxuto
    status: in_progress
  - id: write-architecture
    content: "Escrever ARCHITECTURE.md: pipeline MVP, classes, diagramas, decisão CPU/AMD, estrutura traduzai/"
    status: pending
  - id: write-tasks
    content: "Escrever TASKS.md: Epics 0-7 (MVP) + V2/V3 backlog com critérios de aceite Wuthering Waves"
    status: pending
  - id: write-ui-standards
    content: Escrever UI_GUIDELINES.md (tema cyberpunk/QSS) e CODING_STANDARDS.md (Python, logs, separação UI/core)
    status: pending
  - id: cross-review
    content: "Revisão cruzada dos 5 docs: consistência, riscos AMD/fullscreen, gate Fase 2"
    status: pending
  - id: phase2-ready
    content: "Após aprovação do usuário: congelar arquitetura e iniciar Epic 2 (seleção de região) na Fase 2"
    status: pending
isProject: false
---

# TraduzAI — Plano Fase 1 (Documentação e Arquitetura)

## Estado atual

- Projeto em [`c:\Users\haiku\OneDrive\Documentos\TraduzAI`](c:\Users\haiku\OneDrive\Documentos\TraduzAI): **sem código**, apenas [`RULES.md`](c:\Users\haiku\OneDrive\Documentos\TraduzAI\RULES.md) monolítico (~1400 linhas) com brainstorming, roadmap, snippets de código e regras misturados.
- Objetivo imediato: **não gerar código** — transformar esse material em documentação que faça o Cursor agir como membro da equipe.

## Hardware confirmado e implicações

| Componente | Spec | Impacto no MVP |
|---|---|---|
| CPU | Ryzen 7 5800X | Excelente para OCR (RapidOCR/ONNX) e tradução em CPU se GPU falhar |
| GPU | AMD RX 5500 XT 8GB | **Risco alto**: PyTorch+CUDA (padrão MarianMT) **não usa AMD nativamente no Windows** |
| RAM | 32GB | Suficiente para MarianMT (~300MB) + RapidOCR + jogo |

**Decisão arquitetural a documentar no ARCHITECTURE.md:**

```mermaid
flowchart TD
    subgraph mvp [MVP Traducao]
        A[Texto OCR] --> B{Backend disponivel?}
        B -->|CPU PyTorch| C[MarianMT CPU]
        B -->|ONNX Runtime| D[MarianMT ONNX]
        B -->|DirectML futuro| E[Aceleracao AMD]
    end
    C --> F[Popup PT-BR]
    D --> F
    E --> F
```

- **MVP recomendado**: MarianMT via **CPU** (Ryzen 5800X) — latência ~1-3s por frase curta, aceitável para diálogos sob demanda.
- **OCR**: RapidOCR com ONNX — roda bem em CPU, GPU opcional.
- **V2**: avaliar ONNX Runtime + DirectML para acelerar tradução na RX 5500 XT.
- **Meta de performance MVP**: tradução de legenda curta em **menos de 5 segundos** (critério de sucesso do usuário).

---

## Estrutura alvo: `.rules/`

Criar em [`TraduzAI/.rules/`](c:\Users\haiku\OneDrive\Documentos\TraduzAI\.rules\):

```
TraduzAI/
├── .rules/
│   ├── RULES.md              # Regras do produto (enxuto, normativo)
│   ├── ARCHITECTURE.md       # Módulos, fluxos, classes, dependências
│   ├── TASKS.md              # Backlog MVP → V3 com critérios de aceite
│   ├── UI_GUIDELINES.md      # Tema cyberpunk, QSS, componentes
│   └── CODING_STANDARDS.md   # Python, tipagem, logs, testes
├── RULES.md                  # Manter como índice/redirecionamento ou arquivo legado
└── (código virá na Fase 2)
```

---

## Documento 1: `RULES.md` (refatorado)

**Origem**: extrair e limpar seções normativas do arquivo atual; **remover** snippets de código e duplicações.

**Conteúdo final (~150-250 linhas):**

1. **Visão do produto** — tradutor local inspirado no Lookupper, foco em jogos BR
2. **Filosofia** — Funcionar > Leve > Local > Simples > Arquitetura
3. **Restrições absolutas**
   - Offline após download inicial dos modelos
   - Sem APIs pagas/obrigatórias
   - Sem OCR/monitoramento contínuo no MVP
4. **Stack permitida/proibida** (Python 3.12+, PyQt6, RapidOCR, mss, MarianMT, SQLite, keyboard/pynput)
5. **Fluxo MVP Wuthering Waves** (11 passos que o usuário definiu)
6. **Fora de escopo MVP** (overlay, região monitorada, multi-idioma, detecção automática)
7. **Critério de sucesso MVP** — ALT+Q → seleção → tradução PT em poucos segundos sem trocar janela
8. **Ordem de implementação** — Fases 1-7 do MVP apenas; Fases 8-10 marcadas como V2/V3
9. **Requisitos de performance** — ocioso quando parado; sem loops agressivos
10. **Identidade visual** — referência ao UI_GUIDELINES.md (não duplicar paleta inteira)

**Ação**: mover conteúdo narrativo/brainstorming para seção `docs/CONTEXT.md` opcional ou apagar após extração.

---

## Documento 2: `ARCHITECTURE.md`

### Diagrama do pipeline MVP

```mermaid
sequenceDiagram
    participant User
    participant Hotkey as HotkeyManager
    participant Selector as RegionSelector
    participant Capture as ScreenCapture
    participant OCR as OcrEngine
    participant Trans as Translator
    participant Popup as TranslationPopup
    participant Tray as SystemTray

    User->>Hotkey: ALT+Q
    Hotkey->>Selector: show_overlay()
    User->>Selector: drag_region
    Selector->>Capture: grab(region)
    Capture->>OCR: extract_text(image)
    OCR->>Trans: translate(en_text)
    Trans->>Popup: show(pt_text)
    Popup->>User: auto_dismiss(5s)
    Tray-->>User: background_idle
```

### Estrutura de pastas (congelada)

```
traduzai/
├── main.py                 # Entry point, wiring
├── config.py               # Atalhos, timeouts, paths
├── core/
│   ├── capture.py          # mss: grab região
│   ├── ocr.py              # RapidOCR wrapper
│   ├── translator.py       # MarianMT pipeline
│   ├── cache.py            # V2 — SQLite
│   └── hotkeys.py          # ALT+Q global
├── ui/
│   ├── tray.py             # QSystemTrayIcon + menu
│   ├── popup.py            # Popup tradução cyberpunk
│   └── selector.py         # Overlay transparente seleção
├── data/                   # cache.db, config.json
├── models/                 # marian en-pt (download once)
├── assets/                 # ícone bandeja, QSS
└── tests/
    ├── test_ocr.py
    ├── test_translator.py
    └── test_pipeline.py
```

### Proposta de classes (MVP)

| Classe | Responsabilidade | Por que classe e não só funções |
|---|---|---|
| `AppController` | Orquestra hotkey → pipeline → popup | Centraliza estado da aplicação (idle, selecting, processing) |
| `ScreenCapture` | Captura região via mss | Encapsula monitor DPI / coordenadas |
| `OcrEngine` | Carrega RapidOCR uma vez, expõe `extract(image) -> str` | Modelo pesado — instância única (singleton) |
| `Translator` | Carrega MarianMT, expõe `translate(text) -> str` | Mesmo motivo — evita recarregar modelo |
| `RegionSelector` | Overlay PyQt6 fullscreen transparente | Estado de UI + eventos mouse |
| `TranslationPopup` | Exibe resultado, auto-close timer | Widget reutilizável com QSS |
| `SystemTrayApp` | Ícone bandeja, menu Sair/Config | Ciclo de vida Qt |
| `HotkeyManager` | Registra ALT+Q | Isola biblioteca keyboard/pynput |

**`self` e `__init__` (nota pedagógica no doc):**
- `__init__`: carrega recursos pesados (modelos) **uma vez** na inicialização
- `self`: referência ao objeto para métodos acessarem estado (ex.: `self._engine`)

### Módulos por versão

| Módulo | MVP | V2 | V3 |
|---|---|---|---|
| Captura + Seleção | sim | — | — |
| OCR RapidOCR | sim | — | — |
| Tradução MarianMT en→pt | sim | — | — |
| Popup + Bandeja | sim | — | — |
| Hotkey ALT+Q | sim | — | — |
| Cache SQLite | — | sim | — |
| Overlay always-on-top | — | sim | — |
| Região monitorada | — | sim | — |
| NLLB multi-idioma | — | — | sim |

### Pontos de maior complexidade (ordenados)

1. **Região monitorada + diff de imagem** — 7/10 (V2)
2. **Overlay em fullscreen exclusivo** — 8/10 (V2) — anti-cheat, DirectX, focus
3. **Seleção transparente sobre jogo** — 5/10 (MVP) — funciona em janela/borderless primeiro
4. **Tradução local latência** — 6/10 — mitigado por modo manual + CPU Ryzen
5. **AMD GPU aceleração** — 7/10 — adiar para V2 com DirectML/ONNX

---

## Documento 3: `TASKS.md` — Backlog MVP

### Epic 0: Fundação (Sprint 1)
- [ ] Criar estrutura `traduzai/` conforme ARCHITECTURE.md
- [ ] `main.py` + QApplication mínima
- [ ] `config.py` — atalho ALT+Q, timeout popup 5s, paths models/
- [ ] Logging em `data/traduzai.log`
- **Aceite**: app inicia, log registra "TraduzAi iniciado"

### Epic 1: Bandeja (Sprint 2)
- [ ] Ícone cyberpunk na bandeja
- [ ] Menu: Status, Sair
- **Aceite**: app roda em background, fecha pelo menu

### Epic 2: Seleção + Captura (Sprint 3) — **peça central**
- [ ] `RegionSelector`: overlay fullscreen, drag retângulo, ESC cancela
- [ ] `ScreenCapture`: screenshot da região via mss
- [ ] Salvar PNG temporário para debug
- **Aceite**: ALT+Q → selecionar → PNG salvo com área correta

### Epic 3: OCR (Sprint 4)
- [ ] Integrar RapidOCR
- [ ] Pré-processamento: escala, contraste (legendas brancas em fundo escuro)
- **Aceite**: PNG de legenda WW → texto inglês legível

### Epic 4: Tradução (Sprint 5)
- [ ] MarianMT `Helsinki-NLP/opus-mt-en-pt`
- [ ] Download modelos script/documentado
- [ ] Tradução em CPU (documentar latência esperada)
- **Aceite**: "Quest Accepted" → "Missão Aceita"

### Epic 5: Popup (Sprint 6)
- [ ] Popup QSS cyberpunk, always-on-top, canto inferior
- [ ] Auto-dismiss 5s, clique fecha
- **Aceite**: tradução visível sobre desktop

### Epic 6: Hotkey + Pipeline (Sprint 7)
- [ ] Conectar ALT+Q → selector → capture → ocr → translate → popup
- [ ] Loading state mínimo ("Traduzindo...")
- **Aceite**: fluxo completo funciona no desktop

### Epic 7: Teste Wuthering Waves (Sprint 8)
- [ ] Testar em modo janela e borderless
- [ ] Documentar limitações fullscreen
- [ ] Ajustar OCR para fonte do jogo
- **Aceite**: critério de sucesso do usuário atingido

### V2 backlog (não implementar no MVP)
- Cache SQLite
- Overlay permanente
- Região monitorada (CTRL+ALT+T)
- Aceleração AMD via ONNX/DirectML

### V3 backlog
- NLLB multi-idioma (JP/CN/KR → PT)
- Detecção automática de diálogo

---

## Documento 4: `UI_GUIDELINES.md`

Extrair do RULES.md atual (linhas ~1256-1418):

- **Tema**: cyberpunk / HUD futurista
- **Paleta**: Ciano `#00E5FF`, Azul `#0F7FFF`, Roxo `#A855F7`, Fundo `#0B0F14`
- **QSS desde o MVP** — popup e bandeja já nascem estilizados
- **Popup MVP**: pequeno, borda neon, transparência ~90%, canto inferior direito
- **Modo Gamer**: não bloquear input do jogo após fechar popup
- **Referências**: Wuthering Waves UI, Cyberpunk 2077 HUD
- **Componentes**: botões cantos retos, hover glow, animação fade-in 200ms

---

## Documento 5: `CODING_STANDARDS.md`

- Python 3.12+, type hints obrigatórios em `core/`
- Funções < 50 linhas ideal, max 100
- UI separada de lógica — `core/` nunca importa PyQt6
- Logs: `logging` stdlib, níveis INFO/WARNING/ERROR
- Exceções: capturar em fronteiras (OCR, tradução), nunca crash silencioso
- Config via `config.py` + `data/config.json` (não hardcode)
- Testes manuais documentados em TASKS.md; unit tests para OCR/translator isolados
- Dependências: `requirements.txt` pinado
- Comentários: só lógica não óbvia (pré-processamento OCR, workarounds AMD)

---

## Riscos identificados (revisão do RULES.md)

| Risco | Severidade | Mitigação |
|---|---|---|
| MarianMT lento em CPU durante combate | Média | Modo manual; cache V2; frases curtas |
| AMD RX 5500 XT sem CUDA no Windows | Alta | CPU no MVP; ONNX+DirectML na V2 |
| Fullscreen exclusivo bloqueia overlay | Alta | MVP valida janela/borderless; doc clara |
| Anti-cheat flag captura de tela | Média | Testar WW; usar mss (user-mode); disclaimer |
| OCR falha em fontes stylized | Média | Pré-processamento imagem; ajuste por jogo |
| Modelos HF ~500MB download | Baixa | Script setup + doc instalação offline |
| Hotkey global conflita com jogo | Baixa | Atalho configurável em config.json |
| PyQt6 + jogo DirectX performance | Baixa | App ocioso 99% do tempo |

---

## Critério "Arquitetura Congelada" (Fase 2)

A Fase 1 termina quando:

1. Os 5 arquivos em `.rules/` existem e são **consistentes entre si**
2. Um dev externo lê ARCHITECTURE + TASKS e sabe **o que construir primeiro** (Epic 2: seleção)
3. MVP scope está **explícito** — nada de OCR contínuo ou overlay no MVP
4. Riscos AMD/fullscreen estão **documentados com plano B**
5. Critério de teste Wuthering Waves está em TASKS.md com checklist
6. Nenhum código além de `requirements.txt` e script de download de modelos (opcional)

**Pergunta de validação**: *"Se eu sumir por uma semana, outro programador pegaria o Epic 2 sem perguntar nada?"* → Se sim, congelar e iniciar Fase 2 (código).

---

## Ordem de execução da Fase 1 (próximos passos após aprovação)

1. Criar pasta `.rules/`
2. Refatorar `RULES.md` — extrair normas, remover código
3. Escrever `ARCHITECTURE.md` com diagramas e classes
4. Escrever `TASKS.md` com backlog MVP + critérios de aceite
5. Escrever `UI_GUIDELINES.md` e `CODING_STANDARDS.md`
6. Revisão cruzada: pedir ao Cursor *"Revise RULES.md e identifique riscos"* / *"TASKS.md está completo para MVP?"*
7. Gate review: usuário aprova arquitetura congelada → Fase 2 começa pelo Epic 2 (seleção de região)

**Nota pedagógica**: como você está aprendendo Python, a Fase 2 pode ser feita **sprint a sprint** no estilo professor (etapas pequenas), começando por `main.py` + bandeja antes do pipeline completo.
