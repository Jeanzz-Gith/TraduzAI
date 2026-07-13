# TraduzAI — Padrões de Código

## Linguagem e Ambiente

- **Python:** 3.12+ obrigatório
- **Type hints:** obrigatórios em `core/`, recomendados em `ui/`
- **Encoding:** UTF-8 em todos os arquivos
- **Line length:** 100 caracteres máximo (exceção: URLs)

---

## Estrutura de Módulos

### Separação de responsabilidades

**Regra 1:** `core/` **nunca** importa `PyQt6`

```python
# ❌ ERRADO
from traduzai.core.ocr import OcrEngine
from PyQt6.QtWidgets import QLabel

# ✅ CORRETO
from traduzai.core.ocr import OcrEngine
```

**Regra 2:** `ui/` pode importar `core/`, mas não o inverso

```
core/ (lógica pura)
  ↑
  │
ui/ (apresentação)
```

**Regra 3:** `main.py` é o orquestrador (wiring)

```python
from traduzai.core.ocr import OcrEngine
from traduzai.ui.popup import TranslationPopup

# main.py conecta componentes
```

---

## Estilo de Código

### Nomes

| Elemento | Padrão | Exemplo |
|---|---|---|
| Classes | PascalCase | `OcrEngine`, `RegionSelector` |
| Funções/métodos | snake_case | `extract_text()`, `on_button_click()` |
| Constantes | UPPER_SNAKE_CASE | `TIMEOUT_SECONDS`, `DEFAULT_LOG_LEVEL` |
| Privados | prefixo `_` | `self._engine`, `_internal_method()` |
| Módulos | snake_case | `ocr.py`, `translator.py` |

### Comprimento de funções

- **Ideal:** < 50 linhas
- **Máximo:** 100 linhas
- **Método:** quebrar em sub-funções se ultrapassar

```python
# ❌ ERRADO (150 linhas)
def process_image_and_translate():
    # 150 linhas de lógica misturada

# ✅ CORRETO
def process_image_and_translate():
    image = self._preprocess_image()
    text = self._extract_text(image)
    translation = self._translate(text)
    return translation
```

### Docstrings

Usar formato Google/Sphinx para `core/`:

```python
def translate(self, text: str) -> str:
    """Traduz texto para português.

    Args:
        text: Texto em inglês.

    Returns:
        Texto traduzido em português.

    Raises:
        ValueError: Se texto está vazio.
    """
    if not text.strip():
        raise ValueError("Texto não pode estar vazio")
    # implementação
```

---

## Logging

### Configuração

Usar `logging` stdlib (não `print()`):

```python
import logging

logger = logging.getLogger("traduzai.core.ocr")

logger.info("OCR iniciado")
logger.warning("Latência alta: 2.5s")
logger.error("Falha ao carregar modelo", exc_info=True)
```

### Níveis

| Nível | Uso |
|---|---|
| DEBUG | Informações detalhadas (desabilitado em produção) |
| INFO | Eventos importantes (inicialização, fluxos) |
| WARNING | Algo inesperado mas funcional |
| ERROR | Erro grave (falha em componente) |
| CRITICAL | Erro crítico (app vai crashar) |

### Boas práticas

- Não logar senhas, tokens ou dados sensíveis
- Logar exceções com `exc_info=True` quando relevante
- Usar f-strings para mensagens: `logger.info(f"Processado {count} imagens")`

---

## Exceções

### Tratamento

**Regra:** Capturar exceções em fronteiras (entrada de dados, I/O)

```python
# core/ocr.py — sem try/except (deixa erro propagar)
def extract_text(self, image: Image) -> str:
    return self.engine.ocr(image)

# ui/popup.py — captura exceções de UI
def show_translation(self, text: str) -> None:
    try:
        result = self.translator.translate(text)
    except TimeoutError:
        logger.error("Tradução timeout")
        self._show_error("Timeout ao traduzir")
```

### Exceções customizadas

```python
# traduzai/core/exceptions.py
class TraduzAIError(Exception):
    """Exceção base do TraduzAI."""
    pass

class OCRError(TraduzAIError):
    """Erro durante OCR."""
    pass

class TranslationError(TraduzAIError):
    """Erro durante tradução."""
    pass
```

---

## Configuração

### Centralizar em `config.py`

```python
# ❌ ERRADO
HOTKEY = "alt+q"  # em vários arquivos

# ✅ CORRETO
# config.py
HOTKEY = "alt+q"

# core/hotkeys.py
from traduzai.config import HOTKEY
```

### Valores sensíveis

Nunca hardcode:

```python
# ❌ ERRADO
API_KEY = "sk-abc123"

# ✅ CORRETO (carregar de arquivo ou variável de ambiente)
import os
API_KEY = os.getenv("TRADUZAI_API_KEY", "default_value")
```

---

## Type Hints

### Obrigatório em `core/`

```python
# ❌ ERRADO
def extract_text(image):
    return text

# ✅ CORRETO
from PIL import Image

def extract_text(self, image: Image.Image) -> str:
    return self.engine.ocr(image)
```

### Tipos complexos

```python
from typing import Optional, List, Dict

def batch_translate(texts: List[str]) -> Dict[str, str]:
    """Traduz lista de textos."""
    results = {}
    for text in texts:
        results[text] = self.translate(text)
    return results

def get_cache(key: str) -> Optional[str]:
    """Retorna cache ou None se não existir."""
    return self._cache.get(key)
```

---

## Testes

### Testes manuais documentados

Cada Epic deve ter checklist em [TASKS.md](./.rules/TASKS.md):

```markdown
### Teste manual
- [ ] Executar `python -m traduzai.main`
- [ ] Clicar em ALT+Q
- [ ] Selecionar região
- [ ] Verificar popup
```

### Unit tests (quando aplicável)

Arquivo: `tests/test_<modulo>.py`

```python
import unittest
from traduzai.core.ocr import OcrEngine

class TestOcrEngine(unittest.TestCase):
    def setUp(self):
        self.ocr = OcrEngine()

    def test_extract_text_simple(self):
        # test implementation
        pass
```

**Cobertura mínima:** OCR e Translator (componentes críticos)

---

## Dependências

### requirements.txt

Pinado (versões específicas):

```
PyQt6==6.7.0
mss==9.0.1
Pillow==10.4.0
keyboard==0.13.5
transformers==4.41.0
torch==2.4.0
```

### Atualizar conservadoramente

- Não atualizar `torch`/`transformers` sem testar latência
- Testar compatibilidade AMD antes de mergir updates

---

## Comentários

### Quando comentar

Apenas lógica **não óbvia**:

```python
# ❌ ERRADO
x = y + 1  # incrementar y

# ✅ CORRETO
# Aplicar escala 1.2x para compensar DPI do monitor
scaled_width = original_width * 1.2
```

### Comentários de workaround

Sempre documentar por quê:

```python
# WORKAROUND: AMD RX 5500 XT não suporta CUDA no Windows
# Fallback para CPU (ver ARCHITECTURE.md para detalhes)
device = "cpu"  # TODO: adicionar DirectML na V2
```

---

## Commits e PRs

### Mensagem de commit

```
[Epic N] Descrição breve (50 chars max)

Descrição detalhada se necessário.

- Bullet points de mudanças principais
- Referência a CHECKPOINT.md
```

Exemplo:
```
[Epic 2] Implementar RegionSelector

- Overlay fullscreen transparente
- Drag com feedback visual
- ESC cancela, ALT+Q ativa
- Screenshot salvo em data/temp/

Ver CHECKPOINT.md para progresso.
```

---

## Performance

### Monitoramento

- Latência OCR: logar em `core/ocr.py`
- Latência Tradução: logar em `core/translator.py`
- Memory: usar `tracemalloc` para grandes operações

```python
import time
start = time.time()
result = self.ocr.extract(image)
elapsed = time.time() - start
logger.info(f"OCR levou {elapsed:.2f}s")
```

---

## Segurança

- Nunca fazer request HTTP sem timeout
- Validar paths de arquivo antes de abrir
- Não executar código não-sanado
- Logs: remover PII antes de salvar

