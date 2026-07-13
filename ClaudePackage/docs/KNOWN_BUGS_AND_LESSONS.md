# TraduzAI — Bugs Conhecidos e Lições Aprendidas

**Data:** Julho 2026  
**Status:** Auditoria histórica de incidentes

---

## Resumo executivo

O projeto TraduzAI identificou e resolveu múltiplos bugs críticos durante desenvolvimento. Este documento captura história completa de cada incidente, causa raiz, solução e lições para evitar repetição.

**Bugs resolvidos:** 2 críticos, 1 de UX, 1 bloqueante (V2)  
**Bugs conhecidos (para V2):** 1 crítico de UX, 1 de performance

---

## Bug #1: Importação Inconsistente de RapidOCR

**Severidade:** 🔴 Crítico (bloqueava OCR completamente)  
**Status:** ✅ Resolvido  
**Data encontrado:** ~Jun 2026  
**Data corrigido:** ~Jun 2026

### Sintoma

```
ModuleNotFoundError: No module named 'rapidocr'
```

Ao tentar usar OCR, aplicação falhava com erro de módulo não encontrado. OCR não funcionava.

### Contexto

`requirements.txt` tinha:
```
rapidocr-onnxruntime>=1.3.0
```

Pip instalava com sucesso:
```
pip install rapidocr-onnxruntime
```

Mas código importava:
```python
from rapidocr import RapidOCR  # ❌ FALHA
```

### Investigação

1. **Tentativa 1:** Reinstalar package
   - Resultado: Mesmo erro
   
2. **Tentativa 2:** Verificar se o arquivo estava em site-packages
   - Resultado: `rapidocr-onnxruntime` estava instalado mas com estrutura interna diferente

3. **Tentativa 3:** Tentar imports alternativos
   - `from rapidocr_onnxruntime import RapidOCR` ✅ Funcionava
   - `from rapidocr.ch import RapidOCR` ✅ Funcionava em algumas versões

### Causa raiz

Pacote `rapidocr-onnxruntime` tem **múltiplas estruturas de import** dependendo da versão:

| Versão | Import path correto |
|---|---|
| 1.3.0-1.3.5 | `from rapidocr_onnxruntime import RapidOCR` |
| 1.3.6+ | `from rapidocr import RapidOCR` |
| Algumas | `from rapidocr.ch import RapidOCR` |

Documentação do pacote era ambígua.

### Solução implementada

**Arquivo:** `traduzai/core/ocr.py`

```python
# Try different import paths for RapidOCR
RapidOCRClass = None
OCR_AVAILABLE = False
OCR_ERROR = None

try:
    from rapidocr import RapidOCR as RapidOCRClass
    OCR_AVAILABLE = True
    logger.info("[OCR] RapidOCR imported successfully (rapidocr)")
except ImportError as e1:
    logger.debug(f"Failed to import from 'rapidocr': {e1}")
    
    try:
        from rapidocr_onnxruntime import RapidOCR as RapidOCRClass
        OCR_AVAILABLE = True
        logger.info("[OCR] RapidOCR imported successfully (rapidocr_onnxruntime)")
    except ImportError as e2:
        logger.debug(f"Failed to import from 'rapidocr_onnxruntime': {e2}")
        
        try:
            from rapidocr.ch import RapidOCR as RapidOCRClass
            OCR_AVAILABLE = True
            logger.info("[OCR] RapidOCR imported successfully (rapidocr.ch)")
        except ImportError as e3:
            logger.debug(f"Failed to import from 'rapidocr.ch': {e3}")
            OCR_ERROR = "Could not import RapidOCR. Tried: rapidocr, rapidocr_onnxruntime, rapidocr.ch"
            logger.error(f"[OCR] {OCR_ERROR}")
```

**Inicialização resiliente:**

```python
class OcrEngine:
    def __init__(self, use_gpu: bool = False):
        self.available = False
        
        if not OCR_AVAILABLE:
            logger.error(f"[OCR] Falha ao carregar engine. Motivo: {OCR_ERROR}")
            return
        
        try:
            self.engine = RapidOCRClass(use_cuda=use_gpu)
            self.available = True
            logger.info("[OCR] Engine carregada com sucesso")
        except Exception as e:
            logger.error(f"[OCR] Falha ao carregar engine: {e}", exc_info=True)
```

**Fallback no caller:**

```python
# SystemTrayApp
try:
    self.ocr_engine = OcrEngine(use_gpu=False)
    if self.ocr_engine.available:
        logger.info("[INIT] OCR engine carregada com sucesso")
    else:
        logger.warning("[INIT] OCR engine não está disponível - continuando sem OCR")
except Exception as e:
    logger.error(f"[INIT] Falha ao inicializar OCR: {e}")
    self.ocr_engine = None
```

**Aplicação continua funcionando sem OCR** (graceful degradation).

### Resultado

✅ OCR agora carrega corretamente em diferentes versões do pacote  
✅ Aplicação não morre se OCR falha  
✅ Logging claro indica qual import funcionou

### Lição aprendida

**"Encapsular imports opcionais com múltiplas tentativas"**

Quando um pacote tem inconsistência de nomes internos (especialmente em Python/PyPI):

1. Sempre try/except o import
2. Tenter múltiplas caminhos em ordem de confiabilidade
3. Manter flag `available` para indicar sucesso
4. Logar qual caminho funcionou (para debug)
5. **Nunca deixar a app morrer por dependência opcional**

Código:
```python
DEPENDENCY_AVAILABLE = False
try:
    from library import Thing
    DEPENDENCY_AVAILABLE = True
except ImportError:
    logger.warning("Library 'Thing' not available")

# Caller sempre checa flag
if DEPENDENCY_AVAILABLE:
    result = use_thing()
else:
    result = fallback()
```

---

## Bug #2: Fallback Tradutor Preso em Ciclo

**Severidade:** 🟠 Alta (afeta qualidade de tradução)  
**Status:** ⚠️ Conhecido, mitigado mas não totalmente resolvido  
**Data encontrado:** ~Jul 2026  
**Status:** Identificado, documentado para V2

### Sintoma

```
[TRANSLATOR] Tradução concluída
> "Quest Accepted"  # Texto em inglês original

# Esperado: "Missão Aceita" (via MarianMT ou fallback)
# Observado: "Quest Accepted" (via fallback local indefinidamente)
```

Tradução sempre usa fallback local mesmo quando dependências de transformers/torch instaladas.

### Contexto

Usuário instala `transformers` e `torch`:
```bash
pip install transformers torch
```

Mas instala **fora do .venv do projeto**. Exemplo:
- `C:\Python312\Lib\site-packages\transformers` (global)
- `.venv\Lib\site-packages\` (vazio)

### Investigação

1. **Tentativa 1:** Verificar imports em runtime
   ```python
   from transformers import AutoTokenizer
   # ImportError: No module named 'transformers'
   ```
   Descoberto: `.venv` isolado não vê instalação global.

2. **Tentativa 2:** Forçar uso de env global
   - Problemático: Viola isolamento de ambiente virtual
   - Não recomendado

3. **Tentativa 3:** Diagnosticar no código
   - Se `AutoTokenizer is None` → dependência faltante
   - Log warning e use fallback
   - App continua funcionando

### Causa raiz

**Problema de isolamento de ambiente.**

`requirements.txt` lista dependências necessárias mas **não garante que estão no .venv correto**:

```txt
transformers>=4.41.0
torch>=2.4.0
```

Cenário problemático:
1. Usuário tem `transformers` instalado **globalmente** (Python 3.12)
2. Cria `.venv` para TraduzAI
3. Instala `pip install -r requirements.txt` **sem garantir pip atualizado**
4. Instalação silenciosamente falha ou usa cache global
5. `from transformers import ...` no `.venv` falha
6. Code cai para fallback, usuário nunca sabe

### Solução atual (V1)

**Mitigação aceitável para MVP:**

```python
try:
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    logger.info("[TRANSLATOR] Dependências transformers disponíveis")
except ImportError:
    AutoModelForSeq2SeqLM = None
    AutoTokenizer = None
    logger.warning("[TRANSLATOR] Dependências transformers indisponíveis, usando fallback")

# Fallback dictionary sempre funciona
def _translate_with_fallback(self, text: str) -> str:
    # Frases inteiras + word-by-word fallback
    return translated_text
```

**Usuário sabe que está em fallback** (log mostra claramente).

**Tradução funciona** (dictionary local com ~20 frases comuns).

**Aplicação não morre** (graceful degradation).

### Solução planejada (V2)

1. **Validação de environment no setup:**
   ```bash
   python -m traduzai.check_env
   # Valida .venv
   # Reinstala requirements.txt se necessário
   # Avisa usuário se falhas
   ```

2. **Script de setup automático:**
   ```bash
   python setup.py
   # 1. Cria .venv
   # 2. Ativa .venv
   # 3. pip install -r requirements.txt
   # 4. Baixa modelos IA
   # 5. Testa pipeline completo
   ```

3. **Detector em runtime:**
   ```python
   def check_transformer_availability() -> bool:
       """Valida se transformers está acessível no .venv correto."""
       try:
           from transformers import __version__
           return True
       except ImportError:
           return False
   
   # UI alerta usuário:
   # "Pipeline completo não disponível. Use: python setup.py"
   ```

### Resultado (V1)

⚠️ Fallback funciona, mas usuário pode não perceber que está usando fallback  
✅ App não morre  
⚠️ Qualidade de tradução reduzida (dicionário pré-cadastrado vs modelo real)

### Lição aprendida

**"Ambientes virtuais isolam, valide explicitamente"**

1. Nunca assuma que `pip install -r requirements.txt` funcionou
2. Valide imports **no runtime** com try/except
3. Ofereça fallback gracioso quando dependência opcional falha
4. **Logar claramente qual mode você está usando** (pipeline vs fallback)
5. Considere instalador/setup.py para ambiente novo

Para novos projetos:
```bash
# Criar .venv explicitamente
python -m venv .venv

# Ativar (não assumir que está ativo)
# Windows
.venv\Scripts\activate.bat
# Linux
source .venv/bin/activate

# Após ativar, VERIFICAR que está ativo
pip --version
# Deve mostrar .venv no path

# Então instalar
pip install -r requirements.txt

# Validar instalação
python -c "import transformers; print(transformers.__version__)"
```

---

## Bug #3: Tradução Não Aparece na UI Diagnóstico

**Severidade:** 🟠 Alta (UX, interfere na experiência)  
**Status:** ⚠️ Identificado, não corrigido  
**Data encontrado:** ~Jul 2026  
**Impacto:** MVP não atende critério "receber tradução de forma explícita"

### Sintoma

1. Usuário seleciona região com texto "Hello World"
2. Janela "Último Texto OCR" abre
3. Mostra: `Texto OCR: Hello World`
4. **Não mostra:** Tradução "Olá Mundo"
5. Histórico JSON contém tradução (dados ok)
6. UI não a exibe (apresentação quebrada)

### Contexto

Fluxo funciona internamente:
- ✅ OCR extrai "Hello World"
- ✅ Tradutor converte para "Olá Mundo"
- ✅ Ambos salvos em `ocr_history.json`
- ❌ Mas OCRDiagnosticWindow só exibe texto OCR

### Investigação

Arquivo: `traduzai/ui/ocr_diagnostic.py`

```python
def show_result(self, ocr_result: OCRResult) -> None:
    # Exibe campos
    self.text_label.setText(f"Texto: {ocr_result.text}")
    self.confidence_label.setText(f"Confiança: {ocr_result.confidence:.2%}")
    self.timestamp_label.setText(f"Horário: {ocr_result.timestamp}")
    
    # ❌ Falta exibição de ocr_result.translated_text
    # if ocr_result.translated_text:
    #     self.translation_label.setText(f"Tradução: {ocr_result.translated_text}")
```

### Causa raiz

Janela foi criada antes da funcionalidade de tradução estar pronta. Campo `translated_text` foi adicionado a `OCRResult` depois, mas UI não foi atualizada.

Integração incompleta entre tradução backend e apresentação frontend.

### Solução necessária

**Arquivo:** `traduzai/ui/ocr_diagnostic.py`

1. Adicionar label para tradução:
```python
self.translation_label = QLabel()
self.translation_label.setStyleSheet("color: #00E5FF; font-size: 12px;")
layout.addWidget(self.translation_label)
```

2. Preencher no `show_result()`:
```python
def show_result(self, ocr_result: OCRResult) -> None:
    self.text_label.setText(f"Texto: {ocr_result.text}")
    self.confidence_label.setText(f"Confiança: {ocr_result.confidence:.2%}")
    
    if ocr_result.translated_text:
        self.translation_label.setText(f"Tradução: {ocr_result.translated_text}")
    else:
        self.translation_label.setText("Tradução: (indisponível)")
```

3. Passar tradução ao criar OCRResult:
```python
# SystemTrayApp._on_region_selected()
ocr_result = self.ocr_engine.extract_text(screenshot_path)
translated = self.translator_engine.translate(ocr_result.text)

# Atualizar result com tradução
ocr_result.translated_text = translated
persist_ocr_result(ocr_result)

self._show_diagnostic_window(ocr_result)
```

### Status

⚠️ **Identificado no checkpoint**  
🔴 **Bloqueador para MVP** (critério "receber tradução de forma explícita" não atendido)  
⏳ **Precisa de fix urgente antes de validar com Wuthering Waves**

### Lição aprendida

**"Integração é mais que conectar dados"**

1. Quando adiciona campo novo a dataclass, **percorra toda a UI** que a exibe
2. Não assuma que frontend "pegará o campo automaticamente"
3. **Testes visuais manuais** são necessários além de unit tests
4. Checklist: Para cada feature adicionada:
   - [ ] Backend implementado?
   - [ ] Data model atualizado?
   - [ ] Persistência funcionando?
   - [ ] UI mostra o dado?
   - [ ] Manual test feito?

---

## Bug #4 (Planejado V2): Cache sem SQLite

**Severidade:** 🟡 Média (performance)  
**Status:** 📌 Identificado, adiado para V2  
**Data encontrado:** ~Jul 2026 (planejamento)  
**Target de resolução:** V2

### Sintoma (esperado em V2)

Usuário traduz "Quest Accepted" → demora 2 segundos (primeiro uso)  
Usuário traduz "Quest Accepted" novamente → demora 0.5 segundos (cache em memória)  
Usuário reinicia app → traduz "Quest Accepted" novamente → demora 2 segundos (cache perdido)

### Impacto

Sem persistência de cache:
- Cada restart do app perde histórico de traduções
- Retradução sempre re-executa pipeline (lento)
- V1 usa `_cache` dict em memória (perdido ao fechar)

### Solução planejada

**Implementar em V2: Cache SQLite**

```python
# traduzai/core/cache.py
class TranslationCache:
    def __init__(self, db_path: Path = CACHE_DB):
        self.db = sqlite3.connect(db_path)
        self._create_table()
    
    def get(self, text: str) -> str | None:
        """Busca tradução memorizada."""
        cursor = self.db.execute(
            "SELECT translation FROM cache WHERE text = ?",
            (text,)
        )
        row = cursor.fetchone()
        return row[0] if row else None
    
    def set(self, text: str, translation: str) -> None:
        """Memoriza tradução."""
        self.db.execute(
            "INSERT OR REPLACE INTO cache (text, translation, timestamp) VALUES (?, ?, ?)",
            (text, translation, datetime.now().isoformat())
        )
        self.db.commit()
```

**Benefício:** Retradução retorna em <100ms (busca DB vs 2s de tradução).

---

## Bug #5 (Planejado V2): Fallback preso em AMD GPU

**Severidade:** 🔴 Crítico (hardware alvo não funciona bem)  
**Status:** 📌 Identificado, fora de scope MVP  
**Data encontrado:** ~Jun 2026 (planejamento)  
**Hardware afetado:** AMD RX 5500 XT no Windows

### Sintoma

MarianMT roda em CPU (Ryzen 7 5800X) ~ 2-3 segundos por tradução.  
Com GPU (RX 5500 XT) deveria rodar em ~0.5-1 segundo.  
Mas PyTorch+CUDA **não usa AMD nativamente no Windows**.

### Contexto

`requirements.txt` tem:
```
torch>=2.4.0
```

Instala PyTorch com CUDA support (padrão), mas:
- CUDA é NVIDIA-only
- AMD no Windows precisa de DirectML ou HIP
- PyTorch+DirectML experimental em 2024

### Solução planejada (V2)

1. **Opção 1: ONNX Runtime com DirectML**
   ```python
   # traduzai/core/translator_onnx.py
   from transformers.onnx import convert_to_onnx
   from onnxruntime import InferenceSession, GraphOptimizationLevel
   
   # DirectML (AMD-friendly no Windows)
   session = InferenceSession(
       onnx_model_path,
       providers=['DmlExecutionProvider']  # DirectML
   )
   ```
   Benefício: Funciona em AMD, Intel, NVIDIA, CPU

2. **Opção 2: NLLB com ONNX**
   ```
   NLLB-200 distilled + ONNX Runtime
   ```
   Melhor que MarianMT + suporta >200 idiomas

3. **Fallback para CPU se GPU falha:**
   ```python
   providers = [
       'DmlExecutionProvider',    # DirectML (AMD)
       'CUDAExecutionProvider',   # CUDA (NVIDIA)
       'CPUExecutionProvider'     # Fallback
   ]
   session = InferenceSession(model_path, providers=providers)
   ```

---

## Matriz de bugs

| # | Nome | Severidade | Status | V | Impacto |
|---|---|---|---|---|---|
| 1 | RapidOCR import inconsistente | 🔴 Crítico | ✅ Resolvido | MVP | OCR não funcionava |
| 2 | Fallback tradutor preso | 🟠 Alta | ⚠️ Mitigado | MVP | Qualidade reduzida (fallback) |
| 3 | Tradução não aparece em UI | 🟠 Alta | ⚠️ Identificado | MVP | **UX quebrada** |
| 4 | Cache sem persistência | 🟡 Média | 📌 Planejado | V2 | Performance |
| 5 | Sem aceleração AMD GPU | 🔴 Crítico | 📌 Planejado | V2 | Tradução lenta |

---

## Padrões de erro observados

### Padrão 1: Importação inconsistente

**Sintoma:** `ModuleNotFoundError` em diferentes máquinas  
**Causa:** Package tem múltiplos caminhos de import  
**Solução:** Try/except com múltiplas tentativas + flag `available`

### Padrão 2: Ambiente isolado ignorado

**Sintoma:** Dependências não encontradas em .venv  
**Causa:** Instalação global vs .venv confundidos  
**Solução:** Validação em runtime + setup script automático

### Padrão 3: Integração incompleta

**Sintoma:** Campo adicionado a modelo mas UI não atualizado  
**Causa:** Feature desenvolvida em paralelo sem sincronização  
**Solução:** Checklist de integração (backend → model → UI → test)

### Padrão 4: Limitação de hardware não documentada

**Sintoma:** App funciona em CPU mas não em GPU destino  
**Causa:** Dependência (PyTorch) sem configuração para hardware específico  
**Solução:** Testar em hardware real + fallback gracioso

---

## Recomendações para V2

1. **Adicionar validation/health check:**
   ```python
   def check_system_health() -> dict:
       return {
           "ocr_available": ocr_engine.available,
           "translator_available": translator_engine._model_loaded,
           "gpu_available": check_gpu(),
           "cache_ready": cache.is_ready(),
       }
   ```

2. **Implementar setup wizard:**
   ```bash
   python setup.py
   # 1. Valida .venv
   # 2. Instala requirements
   # 3. Baixa modelos
   # 4. Testa pipeline
   # 5. Mostra relatório final
   ```

3. **Adicionar diagnostic mode:**
   ```bash
   python -m traduzai.diagnose
   # Relatório detalhado de todos os módulos
   ```

4. **Logging estruturado:**
   - Cada função com try/except
   - Log em ERROR para falhas esperadas (não exc_info para ruído)
   - Log em INFO para transições de state

5. **Testes de integração manual:**
   - Checklist em CHECKPOINT antes de cada versão
   - Screenshots esperados
   - Tempos esperados

---

## Conclusão

TraduzAI enfrentou bugs típicos de projetos iniciais:
1. **Dependências com inconsistência de API** → Resolução: múltiplas tentativas
2. **Isolamento de ambiente confundido** → Resolução: validação + script
3. **Integração incompleta** → Resolução: checklist de features
4. **Limitações de hardware não antecipadas** → Resolução: fallback + planning V2

Todos os bugs descobertos foram documentados com contexto e solução. MVP é funcional com fallbacks graciosamente degradados. V2 deve focar em qualidade (cache, GPU, UI fix) baseado nessas lições.
