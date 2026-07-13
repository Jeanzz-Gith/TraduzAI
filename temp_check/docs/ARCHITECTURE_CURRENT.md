# TraduzAI — Arquitetura Atual Detalhada

**Data:** Julho 2026  
**Status:** MVP em validação  
**Versão congelada em:** `.rules/ARCHITECTURE.md`

---

## Visão geral de camadas

```
┌──────────────────────────────────────────────────────────┐
│  PRESENTATION (PyQt6)                                    │
│  ├── main_window.py       TraduzAIMainWindow             │
│  ├── tray.py              SystemTrayApp                  │
│  ├── selector.py          RegionSelector (overlay)       │
│  └── ocr_diagnostic.py    OCRDiagnosticWindow            │
├──────────────────────────────────────────────────────────┤
│  ORCHESTRATION                                           │
│  ├── tray.py (cont'd)     Event routing                  │
│  └── main.py              Wiring Qt + app init           │
├──────────────────────────────────────────────────────────┤
│  BUSINESS LOGIC (core/)                                  │
│  ├── capture.py           ScreenCapture (mss)            │
│  ├── ocr.py               OcrEngine (RapidOCR)           │
│  ├── translator.py        TranslatorEngine (MarianMT)    │
│  └── types.py             OCRResult, definitions         │
├──────────────────────────────────────────────────────────┤
│  INFRASTRUCTURE                                          │
│  ├── config.py            Configuração centralizada      │
│  ├── data/                Runtime data (json, logs)      │
│  └── models/              Modelos IA (download)          │
└──────────────────────────────────────────────────────────┘
```

**Regra de ouro:** `core/` nunca importa PyQt6. UI chama core; core não conhece UI.

---

## Detalhamento por módulo

### 1. `traduzai/main.py` — Entry Point

**Responsabilidade:** Inicializar QApplication, conectar componentes, iniciar loop de eventos.

**Código resumido:**
```python
def main() -> int:
    logger = configure_logging()
    app = QApplication([APP_NAME])
    
    main_window = TraduzAIMainWindow()
    tray = SystemTrayApp(app, main_window)
    main_window.bind_tray(tray)
    main_window.show()
    
    return app.exec()
```

**Fluxo de inicialização:**
1. Configure logging em `data/traduzai.log`
2. Cria QApplication (necessário uma vez por processo)
3. Instancia `TraduzAIMainWindow` (interface principal)
4. Instancia `SystemTrayApp` (bandeja do sistema)
5. Liga tray à janela principal (bidirectional binding)
6. Mostra janela
7. Inicia loop de eventos Qt

**Logging:** Cada etapa logged com `[INIT]` prefix.

---

### 2. `traduzai/config.py` — Configuração Centralizada

**Responsabilidade:** Constantes, paths, configuração global.

**Variáveis principais:**
```python
APP_NAME = "TraduzAI"
APP_VERSION = "0.1.0"
HOTKEY = "alt+q"              # Será implementado em V2
POPUP_TIMEOUT_SECONDS = 5.0

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
LOG_FILE = DATA_DIR / "traduzai.log"
TEMP_DIR = DATA_DIR / "temp"
HISTORY_FILE = DATA_DIR / "ocr_history.json"
```

**Função crítica:**
```python
def ensure_dirs() -> None:
    for path in (DATA_DIR, MODELS_DIR, ASSETS_DIR, ICONS_DIR, TEMP_DIR):
        path.mkdir(parents=True, exist_ok=True)
```

Chamada em `configure_logging()` de main.py para garantir diretórios.

**Padrão:** Use `Path` sempre, não strings. Paths relativos ao `BASE_DIR`.

---

### 3. `traduzai/core/capture.py` — Captura de Tela

**Classe:** `ScreenCapture`

**Responsabilidade:** Capturar região especificada da tela e salvar como PNG.

**Métodos principais:**
```python
class ScreenCapture:
    def __init__(self) -> None:
        self.mss = mss.mss()
        self._ensure_screenshot_dir()
    
    def grab(self, region: tuple[int, int, int, int]) -> str:
        """Capture region (x, y, width, height) → return path to PNG."""
        # Valida dimensões
        # Usa mss.grab() com coordenadas mss
        # Converte para PIL Image
        # Salva PNG com timestamp
        # Retorna Path como string
    
    def cleanup_old_captures(self, keep_count: int = 10) -> None:
        """Remove screenshots antigos, mantém N mais recentes."""
```

**Coordenadas mss:** `{'top': y, 'left': x, 'width': w, 'height': h}`

**Saída:**
```
data/temp/screenshots/capture_20260710_162714.png
```

**Tratamento de erros:**
- `ValueError` se width/height <= 0
- `Exception` capturado e logged se grab falha
- App não morre (erro propagado para caller)

**Dependências:** mss, PIL (Pillow)

**Não tem dependência PyQt6** ✅

---

### 4. `traduzai/core/types.py` — Definições de Tipo

**Dataclass:** `OCRResult`

```python
@dataclass
class OCRResult:
    text: str
    confidence: float
    timestamp: datetime
    image_path: str
    translated_text: str | None = None
```

**Uso:** Encapsula resultado de OCR com metadados. Serializável para JSON.

**Não tem dependência PyQt6** ✅

---

### 5. `traduzai/core/ocr.py` — OCR Engine

**Classe:** `OcrEngine`

**Responsabilidade:** Carregar RapidOCR, extrair texto de imagens, gerenciar histórico.

**Arquitetura resiliente:**

```python
# Múltiplas tentativas de import
OCR_AVAILABLE = False
try:
    from rapidocr import RapidOCR
except ImportError:
    try:
        from rapidocr_onnxruntime import RapidOCR
    except ImportError:
        try:
            from rapidocr.ch import RapidOCR
        except ImportError:
            logger.error("[OCR] RapidOCR indisponível")

class OcrEngine:
    def __init__(self, use_gpu: bool = False):
        self.available = False
        if not OCR_AVAILABLE:
            return
        
        try:
            self.engine = RapidOCRClass(use_cuda=use_gpu)
            self.available = True
        except Exception as e:
            logger.error(f"[OCR] Falha ao inicializar: {e}")
```

**Métodos públicos:**
```python
def extract_text(self, image_path: str | Path) -> Optional[OCRResult]:
    """Extrai texto de imagem → retorna OCRResult ou None."""
    # Valida arquivo
    # Se não available, retorna None
    # Chama engine.extract(image_path)
    # Normaliza saída RapidOCR
    # Aplica clean_ocr_text()
    # Retorna OCRResult
```

**Funções auxiliares:**

```python
def clean_ocr_text(text: str) -> str:
    """Remove artefatos comuns sem alterar histórico bruto.
    Exemplos:
    - "HelloWorld" → "Hello World" (camelCase)
    - "WebblooksSpaceTelescope" → "Webb looks Space Telescope"
    """

def normalize_ocr_output(raw_result: object) -> tuple[str, float]:
    """Converte saída RapidOCR em (text, average_confidence).
    Suporta múltiplos formatos de saída."""

def persist_ocr_result(result: OCRResult, translated_text: str | None = None) -> None:
    """Salva resultado em data/ocr_history.json com timestamp."""
```

**Histórico:**
- Arquivo: `data/ocr_history.json`
- Formato: Array de objetos com campos:
  ```json
  {
    "timestamp": "2026-07-10T16:27:14.123456",
    "image_path": "data/temp/screenshots/...",
    "ocr_text": "texto original",
    "translated_text": "tradução opcional"
  }
  ```

**Não tem dependência PyQt6** ✅ (mas tem dependência opcional: rapidocr-onnxruntime)

---

### 6. `traduzai/core/translator.py` — Tradução Engine

**Classe:** `TranslatorEngine`

**Responsabilidade:** Traduzir inglês → português local, com fallback dictionary.

**Arquitetura em camadas:**

```python
class TranslatorEngine:
    DEFAULT_MODEL_NAME = "Helsinki-NLP/opus-mt-tc-big-en-pt"
    
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME):
        self._tokenizer = None
        self._model = None
        self._cache = {}
        self._model_loaded = False
```

**Pipeline de tradução:**

1. **Requisição:** `translate("Quest Accepted")`

2. **Valida:** Remove espaços, retorna "" se vazio

3. **Cache check:** Se tradução já existe, retorna (rápido)

4. **Load model:** Se primeira chamada e dependências disponíveis:
   - Tenta carregar tokenizer + model via `transformers`
   - Se falha (módulo não instalado ou modelo não encontrado), seta flag
   - Log warning, continua com fallback

5. **Tenta pipeline:**
   ```python
   if self._model is not None and self._tokenizer is not None:
       encoded = self._tokenizer(text, return_tensors="pt", ...)
       generated = self._model.generate(**encoded, ...)
       decoded = self._tokenizer.batch_decode(generated, ...)
       return decoded[0]
   ```

6. **Se pipeline falha, fallback:**
   ```python
   return self._translate_with_fallback(cleaned)
   ```

7. **Fallback dictionary:**
   - Frases inteiras (case-insensitive): `{"quest accepted": "Missão Aceita", ...}`
   - Palavras isoladas com regex: `{"hello": "olá", ...}`
   - Preserva capitalização original
   - Retorna texto original se sem match

8. **Cache:** Salva resultado para próximas vezes

**Comportamento key:**
- `is_available()` retorna `True` sempre (porque fallback sempre funciona)
- Aplicação **não morre** se modelo não carrega
- Fallback local garante mínimo de funcionalidade

**Dependências opcionais:**
- `transformers>=4.41.0`
- `torch>=2.4.0`
- `sentencepiece>=0.2.0`

Se não instaladas: fallback local, sem erro.

**Modelo local:** Buscado em `%LOCALAPPDATA%/TraduzAI/models/opus-mt-tc-big-en-pt` (Windows)

**Não tem dependência PyQt6** ✅ (mas tem dependências opcionais ML)

---

### 7. `traduzai/ui/tray.py` — System Tray

**Classe:** `SystemTrayApp`

**Responsabilidade:** Ícone na bandeja, menu, orquestra captura → OCR → tradução → diagnóstico.

**Estrutura:**
```python
class SystemTrayApp:
    def __init__(self, app: QApplication, parent_window):
        self.app = app
        self.parent_window = parent_window
        
        self.screen_capture = ScreenCapture()
        self.ocr_engine = OcrEngine(use_gpu=False)
        self.translator_engine = TranslatorEngine()
        
        self.tray = QSystemTrayIcon()
        self._create_menu()
        self.tray.show()
```

**Menu:**
```
Abrir TraduzAI
─────────────────
Selecionar Região (Teste)
─────────────────
Último Texto OCR
Histórico OCR
─────────────────
Abrir Logs
Abrir Screenshots
Abrir Pasta do Projeto
─────────────────
Sair
```

**Event handlers principais:**

```python
def _on_test_region_selector(self):
    """ALT+Q manual (hotkey vem em V2)"""
    self.region_selector = RegionSelector()
    self.region_selector.region_selected.connect(self._on_region_selected)
    self.region_selector.show_overlay()

def _on_region_selected(self, region: tuple):
    """Fluxo: captura → OCR → tradução → diagnóstico"""
    x, y, w, h = region
    screenshot_path = self.screen_capture.grab((x, y, w, h))
    
    ocr_result = self.ocr_engine.extract_text(screenshot_path)
    if ocr_result:
        translated = self.translator_engine.translate(ocr_result.text)
        persist_ocr_result(ocr_result, translated)
        
        self._show_diagnostic_window(ocr_result)
```

**Janela diagnóstico:** `OCRDiagnosticWindow` (cyberpunk theme)

---

### 8. `traduzai/ui/selector.py` — Region Selector Overlay

**Classe:** `RegionSelector`

**Responsabilidade:** Overlay fullscreen transparente para seleção de região.

**Signals:**
```python
region_selected = pyqtSignal(tuple)      # (x, y, width, height)
selection_cancelled = pyqtSignal()
```

**Fluxo visual:**
1. `show_overlay()` → fullscreen, tela escurece
2. Mouse press → `_start_point`
3. Mouse move → desenha retângulo feedback (neon ciano `#00E5FF`)
4. Mouse release → calcula dimensões normalizadas
5. Emite signal `region_selected` com (x, y, w, h)
6. Overlay fecha

**ESC cancela seleção.**

**Normalization:**
```python
x1 = min(self._start_point.x(), self._end_point.x())
y1 = min(self._start_point.y(), self._end_point.y())
x2 = max(self._start_point.x(), self._end_point.x())
y2 = max(self._start_point.y(), self._end_point.y())

width = x2 - x1
height = y2 - y1
```

Suporta drag em qualquer direção.

---

### 9. `traduzai/ui/ocr_diagnostic.py` — OCR Diagnostic Window

**Classe:** `OCRDiagnosticWindow`

**Responsabilidade:** Exibir resultado de OCR com tema cyberpunk.

**Tema:**
- Fundo: `#0B0F14` (quase preto)
- Texto: `#00E5FF` (neon ciano)
- Borda: `#A855F7` (roxo)

**Conteúdo:**
- Título: "Último Texto OCR"
- Texto extraído
- Confiança (0.0-1.0)
- Timestamp
- Tradução (quando disponível)
- Botão "Copiar Texto" (copia para clipboard)

**Stylesheet:**
```python
"QLabel { color: #00E5FF; font-size: 12px; }"
"QPushButton { background: #0F7FFF; border: 1px solid #00E5FF; }"
```

**Segunda janela:** `OCRHistoryWindow` (mostra histórico completo com scroll)

---

### 10. `traduzai/ui/main_window.py` — Main Window (UI Foundation)

**Classe:** `TraduzAIMainWindow`

**Responsabilidade:** QMainWindow principal com navegação e múltiplos painéis.

**Componentes:**
- `NavigationPanel`: Sidebar com botões
- `CentralPanel`: Conteúdo principal
- `HomePage`: Página inicial
- `RebeccaPanel`, `LucyPanel`: Personagens (referência visual)
- `StatusPanel`: Status da app
- `ScanlineOverlay`: Efeito visual cyberpunk

**Asset discovery:**
```python
def discover_ui_assets() -> UIAssets:
    """Busca assets opcionais em assets/ui_references/"""
    reference_root = ASSETS_DIR / "ui_references"
    # Procura por moon, rebecca, lucy, concept
    return UIAssets(moon=..., rebecca=..., lucy=..., concept=...)
```

---

## Fluxo de dados completo (pipeline)

```
USUÁRIO
    ↓
[Menu Bandeja] "Selecionar Região"
    ↓
SystemTrayApp._on_test_region_selector()
    ↓
RegionSelector.show_overlay()
    ↓
USUÁRIO arrasta retângulo
    ↓
RegionSelector.mouseMoveEvent() → paint feedback
    ↓
USUÁRIO solta mouse
    ↓
RegionSelector.region_selected.emit((x, y, w, h))
    ↓
SystemTrayApp._on_region_selected(region)
    ↓
ScreenCapture.grab(region)
    ├─ Salva PNG em data/temp/screenshots/
    └─ Retorna Path
    ↓
OcrEngine.extract_text(image_path)
    ├─ Valida arquivo
    ├─ Chama self.engine(image_path)
    ├─ normalize_ocr_output(raw)
    ├─ clean_ocr_text(text)
    └─ Retorna OCRResult
    ↓
TranslatorEngine.translate(ocr_text)
    ├─ Check cache
    ├─ Tenta pipeline (se modelo disponível)
    ├─ Se falha, fallback dictionary
    └─ Retorna translated_text
    ↓
persist_ocr_result(ocr_result, translated_text)
    ├─ Load histórico anterior
    ├─ Append entrada nova
    └─ Salva JSON em data/ocr_history.json
    ↓
SystemTrayApp._show_diagnostic_window(ocr_result)
    ├─ Cria OCRDiagnosticWindow
    ├─ Exibe texto OCR
    ├─ Exibe tradução
    └─ Mostra tema cyberpunk
    ↓
USUÁRIO vê resultado em dialog
```

---

## Diagramas de sequência

### Fluxo Seleção → Captura

```
RegionSelector         ScreenCapture
       │                      │
       │ region_selected      │
       │ (x,y,w,h)            │
       ├──────────────────────→
       │                      │ grab()
       │                      ├─ validate
       │                      ├─ mss.grab()
       │                      ├─ PIL.save()
       │                      └─ return path
       │                      │
       ←──────────────────────┤
   (path returned)
```

### Fluxo OCR → Tradução

```
OcrEngine              TranslatorEngine
       │                      │
       │ extract_text()       │
       │                      │
       ├─ rapidocr()          │
       ├─ normalize()         │
       └─ clean()             │
       │                      │
       ├─ translate()         │
       │                      │
       │ ocr_text             │
       ├─────────────────────→
       │                      │ translate()
       │                      ├─ cache check
       │                      ├─ try pipeline
       │                      ├─ if fail → fallback
       │                      └─ return translation
       │                      │
       ←─────────────────────┤
   (translated text)
```

---

## Padrões de código observados

### 1. Logging com prefixos

```python
logger.info("[INIT] Aplicação iniciada")
logger.info("[OCR] Engine carregada")
logger.warning("[TRANSLATOR] Modelo falhou, usando fallback")
logger.error("[CAPTURE] Falha ao salvar screenshot")
```

Facilita grep/debug. Prefixo indica módulo.

### 2. Graceful degradation

```python
if not OCR_AVAILABLE:
    logger.error("[OCR] RapidOCR indisponível")
    self.ocr_engine = None  # Continue sem OCR

# Caller checa .available antes de usar
if ocr_engine.available:
    result = ocr_engine.extract_text(path)
```

Aplicação não morre por dependência opcional.

### 3. Dataclasses para tipos

```python
@dataclass
class OCRResult:
    text: str
    confidence: float
    timestamp: datetime
    ...
```

Type safety, fácil serialização JSON.

### 4. Signals para async communication

```python
region_selected = pyqtSignal(tuple)

# Emit
self.region_selected.emit((x, y, w, h))

# Connect
selector.region_selected.connect(handler)
```

Desacopla UI de lógica.

### 5. Path relativos

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Use sempre Path, não strings
screenshot_dir = DATA_DIR / "temp" / "screenshots"
```

Funciona em Windows/Linux sem ajustes.

---

## Dependências de módulo

```
main.py
├── QApplication (PyQt6)
├── TraduzAIMainWindow
├── SystemTrayApp
└── config (logging setup)

SystemTrayApp
├── QApplication, QMenu, QSystemTrayIcon (PyQt6)
├── ScreenCapture (core)
├── OcrEngine (core)
├── TranslatorEngine (core)
├── RegionSelector (ui)
├── OCRDiagnosticWindow (ui)
└── persist_ocr_result (core)

RegionSelector
├── QWidget, QPoint, QRect (PyQt6)
└── QColor, QPainter, QPen (PyQt6.QtGui)

OcrEngine
├── rapidocr (ONNX)
└── OCRResult (core/types)

TranslatorEngine
├── transformers (opcional)
├── torch (opcional)
└── re (stdlib)

ScreenCapture
├── mss
├── PIL (Pillow)
└── logging (stdlib)
```

**Regra:** core/* não importa PyQt6. ✅ Mantida.

---

## Performance considerations

### Carregamento de modelos

- **RapidOCR:** ~100MB, carregado na inicialização de `OcrEngine`
- **MarianMT:** ~300MB, carregado na primeira chamada a `translate()`
- Ambos carregam uma vez e reutilizam (singleton pattern implícito)

### Cache

- `TranslatorEngine._cache`: Dicionário em memória
- `OcrEngine._last_result`: Último resultado em memória
- `persist_ocr_result()`: Salva em JSON (I/O assíncrono possível em V2)

### CPU usage

- Aplicação ociosa: <1% CPU, ~100MB RAM (Qt + Python runtime)
- Durante OCR: ~20-30% CPU (RapidOCR ONNX)
- Durante tradução: ~50-80% CPU (MarianMT no Ryzen 7 5800X)
- Meta MVP: legenda completa em <5 segundos

### Futuro (V2)

- Cache SQLite para retradução instant
- Background thread para OCR+tradução não bloquear UI
- Compressão de histórico (JSON pode crescer)

---

## Segurança e tratamento de erros

### Estratégia geral

1. **Captura em fronteiras** (OCR, tradução, captura)
   ```python
   try:
       result = self.engine(image_path)
   except Exception as e:
       logger.error(f"[OCR] Falha: {e}", exc_info=True)
       return None  # Graceful
   ```

2. **Validação de input**
   ```python
   if width <= 0 or height <= 0:
       raise ValueError(f"Invalid region dimensions: {width}x{height}")
   ```

3. **Log completo com exc_info**
   ```python
   logger.error("Error message", exc_info=True)  # Print traceback
   ```

### Riscos não mitigados

- **OCR em fontes estilizadas:** Pode falhar (sem pré-processamento avançado)
- **AMD GPU acceleration:** Não implementado (futura)
- **Fullscreen exclusivo:** Pode bloquear overlay (testar Wuthering Waves)
- **Anti-cheat flags:** mss é user-mode mas pode ser flagged

---

## Próximos passos arquiteturais

### Epic 6: Hotkey ALT+Q

**Arquivo a criar:** `traduzai/core/hotkeys.py`

```python
class HotkeyManager:
    def __init__(self, callback: Callable[[], None]):
        self.callback = callback
    
    def start_listening(self):
        # Use keyboard ou pynput para registrar ALT+Q global
        keyboard.add_hotkey(HOTKEY, self.callback)
```

**Integração:** SystemTrayApp._on_translate_requested() ao invés de menu manual.

### V2: Cache SQLite

**Arquivo a criar:** `traduzai/core/cache.py`

```python
class TranslationCache:
    def __init__(self, db_path: Path):
        self.db = sqlite3.connect(db_path)
        self._create_table()
    
    def get(self, text: str) -> str | None:
        """Busca tradução memorizada."""
    
    def set(self, text: str, translation: str) -> None:
        """Memoriza tradução."""
```

**Benefício:** Retradução instantânea (0s vs 1-3s).

### V2: Overlay sempre visível

**Arquivo a criar:** `traduzai/ui/overlay_always_on_top.py`

- HUD permanente sobre desktop
- Clique direito para opções
- Drag para mover
- Mouse-over detected regions → auto-translate

---

## Conclusão

TraduzAI segue arquitetura em camadas com separação clara entre UI (PyQt6) e lógica (core). Pipeline é resiliente com graceful degradation em múltiplos pontos. Código é bem-instrumentado (logging com prefixos) facilitando debug. Padrões são consistentes (dataclasses, signals, paths relativos).

Pronto para fase de validação real (Wuthering Waves) e expansão para V2.
