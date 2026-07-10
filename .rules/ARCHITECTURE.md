# TraduzAI — Arquitetura

Documento técnico congelado para o MVP. Alterações exigem revisão explícita.

---

## Visão geral

TraduzAI é uma aplicação desktop Windows em Python com arquitetura em camadas:

```
┌─────────────────────────────────────────┐
│  UI (PyQt6)                             │
│  tray · popup · selector                │
├─────────────────────────────────────────┤
│  Orquestração                           │
│  AppController · HotkeyManager          │
├─────────────────────────────────────────┤
│  Core (sem dependência de UI)           │
│  capture · ocr · translator · cache     │
├─────────────────────────────────────────┤
│  Infra                                  │
│  config · logging · models/             │
└─────────────────────────────────────────┘
```

**Regra de ouro:** `core/` nunca importa PyQt6. UI chama core; core não conhece UI.

---

## Pipeline MVP

```mermaid
sequenceDiagram
    participant User
    participant Hotkey as HotkeyManager
    participant App as AppController
    participant Selector as RegionSelector
    participant Capture as ScreenCapture
    participant OCR as OcrEngine
    participant Trans as Translator
    participant Popup as TranslationPopup
    participant Tray as SystemTray

    User->>Hotkey: ALT+Q
    Hotkey->>App: on_translate_requested()
    App->>Selector: show_overlay()
    User->>Selector: drag_region
    Selector->>App: region_selected(x,y,w,h)
    App->>Capture: grab(region)
    Capture->>OCR: extract_text(image)
    OCR->>Trans: translate(en_text)
    Trans->>Popup: show(pt_text)
    Popup->>User: auto_dismiss_5s
    Note over Tray: idle em background
```

---

## Estrutura de pastas

```
TraduzAI/
├── .rules/                    # Documentação (este diretório)
├── traduzai/                  # Código-fonte
│   ├── main.py                # Entry point, wiring Qt + controller
│   ├── config.py              # Constantes, paths, leitura config.json
│   ├── core/
│   │   ├── __init__.py
│   │   ├── capture.py         # ScreenCapture — mss grab região
│   │   ├── ocr.py             # OcrEngine — RapidOCR wrapper
│   │   ├── translator.py      # Translator — MarianMT pipeline
│   │   ├── hotkeys.py         # HotkeyManager — ALT+Q global
│   │   └── cache.py           # TranslationCache — V2, SQLite
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── tray.py            # SystemTrayApp
│   │   ├── popup.py           # TranslationPopup
│   │   └── selector.py        # RegionSelector overlay
│   ├── data/                  # config.json, traduzai.log, cache.db
│   ├── models/                # MarianMT en-pt (download once)
│   ├── assets/                # ícone bandeja, styles.qss
│   └── tests/
│       ├── test_ocr.py
│       ├── test_translator.py
│       └── test_pipeline.py
├── requirements.txt
└── RULES.md                   # Índice → .rules/
```

---

## Classes MVP

### AppController

| Aspecto | Detalhe |
|---|---|
| **Responsabilidade** | Orquestra hotkey → seleção → pipeline → popup |
| **Estado** | `idle`, `selecting`, `processing` |
| **Por que classe** | Centraliza fluxo e evita acoplamento entre UI e core |

```python
# Interface conceitual (não implementar aqui)
class AppController:
    def __init__(self, capture, ocr, translator, selector, popup, tray): ...
    def on_hotkey_pressed(self) -> None: ...
    def on_region_selected(self, region: Region) -> None: ...
    def run_pipeline(self, region: Region) -> None: ...
```

### ScreenCapture

| Aspecto | Detalhe |
|---|---|
| **Recebe** | Coordenadas `(x, y, width, height)` em pixels da tela |
| **Retorna** | `PIL.Image` ou bytes PNG da região |
| **Quando usar** | Após usuário confirmar seleção |
| **Biblioteca** | mss |

Trata DPI scaling do Windows quando necessário.

### OcrEngine

| Aspecto | Detalhe |
|---|---|
| **Recebe** | Imagem (PIL.Image ou path) |
| **Retorna** | `str` — texto extraído, linhas unidas por `\n` |
| **Quando usar** | Uma instância única; modelo carregado em `__init__` |
| **Biblioteca** | RapidOCR (ONNX) |

Pré-processamento recomendado para legendas de jogos (escala, contraste, binarização opcional).

### Translator

| Aspecto | Detalhe |
|---|---|
| **Recebe** | `str` em inglês |
| **Retorna** | `str` em português |
| **Quando usar** | Após OCR; instância única |
| **Modelo MVP** | `Helsinki-NLP/opus-mt-en-pt` |

### RegionSelector (UI)

| Aspecto | Detalhe |
|---|---|
| **Responsabilidade** | Overlay fullscreen semi-transparente; drag para retângulo |
| **Eventos** | Mouse down → drag → mouse up = região; ESC = cancelar |
| **Retorna** | `Region(x, y, w, h)` via signal/callback |

### TranslationPopup (UI)

| Aspecto | Detalhe |
|---|---|
| **Responsabilidade** | Exibir texto traduzido |
| **Comportamento** | Always-on-top, canto inferior direito, auto-close 5s, clique fecha |
| **Estilo** | QSS cyberpunk — ver [UI_GUIDELINES.md](./UI_GUIDELINES.md) |

### SystemTrayApp (UI)

| Aspecto | Detalhe |
|---|---|
| **Responsabilidade** | Ícone bandeja, menu Status / Sair |
| **Comportamento** | App não aparece na barra de tarefas após minimizar |

### HotkeyManager

| Aspecto | Detalhe |
|---|---|
| **Responsabilidade** | Registrar atalho global ALT+Q |
| **Callback** | Chama `AppController.on_hotkey_pressed()` |
| **Biblioteca** | keyboard ou pynput (escolher uma, documentar em config) |

---

## Nota pedagógica: `self` e `__init__`

Classes como `OcrEngine` e `Translator` carregam modelos pesados **uma vez** em `__init__`:

- `__init__`: inicialização; carrega RapidOCR / MarianMT para memória
- `self`: referência ao objeto; métodos usam `self._engine` para reutilizar o modelo

Funções soltas recarregariam o modelo a cada tradução — inviável.

---

## Decisão: tradução em CPU (AMD RX 5500 XT)

```mermaid
flowchart TD
    A[Texto do OCR] --> B{Backend traducao}
    B -->|MVP| C[MarianMT CPU PyTorch]
    B -->|V2 opcional| D[MarianMT ONNX Runtime]
    B -->|V2 opcional| E[DirectML AMD]
    C --> F[Popup PT-BR]
    D --> F
    E --> F
```

| Opção | MVP | Motivo |
|---|---|---|
| MarianMT CPU | **Sim** | CUDA não funciona em AMD no Windows; Ryzen 5800X é capaz |
| MarianMT GPU AMD | Não | Requer DirectML/ROCm — complexidade V2 |
| APIs online | Não | Viola restrições do produto |

**Latência esperada MVP (CPU):** 1–3s frase curta; até 5s frase longa. Aceitável para diálogos sob demanda.

**OCR:** RapidOCR ONNX em CPU — adequado para legendas pontuais.

---

## Módulos por versão

| Módulo | MVP | V2 | V3 |
|---|---|---|---|
| Seleção + captura | ✓ | | |
| OCR RapidOCR | ✓ | | |
| Tradução MarianMT en→pt | ✓ | | |
| Popup + bandeja | ✓ | | |
| Hotkey ALT+Q | ✓ | | |
| Cache SQLite | | ✓ | |
| Overlay always-on-top | | ✓ | |
| Região monitorada CTRL+ALT+T | | ✓ | |
| Aceleração AMD DirectML | | ✓ | |
| NLLB multi-idioma | | | ✓ |
| Detecção automática diálogo | | | ✓ |

---

## Complexidade por componente

| Componente | Dificuldade | Versão | Notas |
|---|---|---|---|
| Fundação + logs | 2/10 | MVP | Organização |
| Bandeja | 4/10 | MVP | PyQt6 QSystemTrayIcon |
| Seleção transparente | 5/10 | MVP | Funciona janela/borderless primeiro |
| Captura mss | 2/10 | MVP | Biblioteca madura |
| OCR RapidOCR | 3/10 | MVP | Ajuste pré-processamento por jogo |
| Tradução MarianMT CPU | 6/10 | MVP | Memória ~300MB, latência CPU |
| Popup QSS | 5/10 | MVP | Always-on-top |
| Hotkey global | 4/10 | MVP | Conflitos configuráveis |
| Cache SQLite | 4/10 | V2 | Lookup texto→tradução |
| Região monitorada | 7/10 | V2 | Diff de imagem, polling leve |
| Overlay fullscreen | 8/10 | V2 | DirectX, anti-cheat, focus |
| AMD GPU aceleração | 7/10 | V2 | ONNX + DirectML |

---

## Riscos técnicos

| Risco | Severidade | Mitigação |
|---|---|---|
| MarianMT lento em CPU | Média | Modo manual; cache V2; frases curtas |
| AMD sem CUDA no Windows | Alta | CPU no MVP; DirectML V2 |
| Fullscreen exclusivo bloqueia overlay | Alta | MVP: janela/borderless; doc limitações |
| Anti-cheat flag captura | Média | mss user-mode; testar WW; disclaimer |
| OCR falha em fontes stylized | Média | Pré-processamento; screenshots debug |
| Modelos HF ~500MB | Baixa | Script setup; uso offline pós-download |
| Hotkey conflita com jogo | Baixa | Atalho configurável em config.json |

---

## Dependências (requirements.txt — referência)

```
PyQt6>=6.6
mss>=9.0
Pillow>=10.0
rapidocr-onnxruntime>=1.3
transformers>=4.36
torch>=2.1
keyboard>=0.13
```

Versões exatas serão pinadas na Fase 2.

---

## Fluxo de dados (tipos)

```python
# Tipos conceituais — definir em traduzai/core/types.py na Fase 2
@dataclass
class Region:
    x: int
    y: int
    width: int
    height: int

@dataclass
class TranslationResult:
    original: str
    translated: str
    source_lang: str = "en"
    target_lang: str = "pt"
```

---

## Gate: arquitetura congelada

Esta arquitetura está **aprovada para MVP** quando:

1. [RULES.md](./RULES.md), [TASKS.md](./TASKS.md) e este documento são consistentes.
2. Primeiro código implementa **Epic 2** (seleção + captura) após fundação.
3. Nenhum agente adiciona OCR contínuo, overlay ou multi-idioma ao MVP.

**Pergunta de validação:** *Um dev externo lê TASKS Epic 2 e implementa seleção de região sem perguntar nada?*
