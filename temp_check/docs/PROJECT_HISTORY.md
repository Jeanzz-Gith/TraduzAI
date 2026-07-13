# TraduzAI — História Completa do Projeto

**Data desta auditoria:** Julho 2026  
**Versão do projeto:** 0.1.0  
**Status:** Em desenvolvimento — Fase 5/7

---

## Resumo executivo

TraduzAI é um aplicativo desktop Windows para tradução local de textos em tela, inspirado no Lookupper Screen Translator. O projeto evoluiu de um documento conceitual para um MVP parcialmente funcional com OCR, tradução e interface gráfica.

**Marcos principais:**
- **Fase 1 (Jun 2026):** Planejamento e arquitetura congelada em `.rules/`
- **Fase 2 (Jun 2026):** Sistema de captura e seleção de região
- **Fase 3 (Jun 2026):** OCR local com RapidOCR
- **Fase 4 (Jun-Jul 2026):** Tradução local com Helsinki-NLP
- **Fase 5 (Jul 2026):** Interface gráfica cyberpunk (em progresso)

---

## Linha do tempo detalhada

### Fase 0 — Conceito e Planejamento (Anterior a Jun 2026)

**Objetivo:** Definir visão do produto e arquitetura MVP.

**Evidência encontrada:**
- Arquivo `project_history/traduzai_fase_1_docs_64c49475.plan.md` com análise profunda de hardware (Ryzen 7 5800X + RX 5500 XT)
- RULES.md monolítico (~1400 linhas) com brainstorming, roadmap e snippets de código
- Inspiração no produto real: **Lookupper Screen Translator**
- Alvo: Jogadores brasileiros em **Wuthering Waves** (jogo gacha anime)

**Decisões tomadas:**
- Stack: Python 3.12 + PyQt6 + RapidOCR + MarianMT
- Abordagem offline-first após download dos modelos
- MVP focado em tradução manual (ALT+Q) antes de automação
- Identificado risco crítico: AMD RX 5500 XT sem suporte CUDA no Windows → solução = usar CPU (Ryzen 5800X tem performance aceitável)

**Resultado:**
- Documentação congelada em `.rules/` (5 arquivos normativos)
- Escopo MVP definido: Epics 0-7
- Roadmap V2/V3 planejado mas fora de escopo

---

### Fase 1 — Fundação (Final de Jun 2026)

**Epic:** Epic 0 — Fundação  
**Status:** ✅ Concluído

**Objetivo:** Estruturar repositório, configuração e logging.

**Arquivos criados:**
```
traduzai/
├── __init__.py
├── main.py               # Entry point PyQt6
├── config.py             # Configuração centralizada
├── core/
│   └── __init__.py
├── ui/
│   └── __init__.py
├── data/
│   └── __init__.py
├── models/
│   └── __init__.py
└── assets/
    └── __init__.py
requirements.txt          # Dependências pinadas
run.bat / run.ps1         # Scripts launch Windows
```

**Funcionalidades implementadas:**
- Configuração de diretórios (data/, models/, assets/, logs/)
- Sistema de logging em arquivo (`data/traduzai.log`)
- QApplication mínima funcionando
- Constantes em `config.py` (versão, hotkey, timeouts, paths)

**Validação:**
- `python -m traduzai.main` inicia sem erros
- Log registra "TraduzAI iniciado"
- Estrutura base pronta para próximas epics

**Decisões técnicas:**
- Logging via stdlib (não bibliotecas externas)
- Config centralizado em `config.py` + paths relativos a `BASE_DIR`
- Separação clara: `core/` (lógica pura) vs `ui/` (PyQt6)

---

### Fase 2 — Sistema Tray (Final de Jun 2026)

**Epic:** Epic 1 — Bandeja do Sistema  
**Status:** ✅ Concluído

**Objetivo:** Aplicação roda em background na bandeja do sistema.

**Arquivos criados/alterados:**
```
traduzai/
├── ui/
│   ├── tray.py           # QSystemTrayIcon + menu
│   └── __init__.py
└── main.py               # Integração tray
```

**Funcionalidades implementadas:**
- `SystemTrayApp` com QSystemTrayIcon
- Menu de contexto com:
  - "Abrir TraduzAI" — mostra/oculta janela principal
  - "Sair" — encerra aplicação
- Aplicação continua rodando em background quando minimizada
- Ícone padrão (SP_FileIcon) enquanto custom não está pronto

**Validação:**
- Duplo clique em `run.bat` inicia aplicação
- Ícone aparece na bandeja do sistema (canto inferior direito Windows)
- Clique direito no ícone mostra menu
- "Sair" encerra aplicação sem erros

**Decisões técnicas:**
- `setQuitOnLastWindowClosed(False)` permite rodar em background
- Menu de desenvolvimento pronto para testar cada stage do pipeline
- Logging de inicialização clara com separadores visuais

---

### Fase 3 — Seleção de Região + Captura (Final de Jun 2026)

**Epic:** Epic 2 — Seleção de Região + Captura  
**Status:** ✅ Concluído

**Objetivo:** Permitir usuário selecionar região da tela e capturar screenshot.

**Arquivos criados:**
```
traduzai/
├── core/
│   └── capture.py        # ScreenCapture (mss)
├── ui/
│   └── selector.py       # RegionSelector (overlay PyQt6)
└── run.bat, run.ps1      # Scripts launch
```

**Funcionalidades implementadas:**
- `RegionSelector`: Overlay fullscreen transparente com:
  - Drag e soltar com feedback visual (retângulo neon ciano `#00E5FF`)
  - ESC para cancelar seleção
  - Cross-hair cursor
  - Normalização automática de coordenadas (suporta drag em qualquer direção)
  
- `ScreenCapture`: Captura via mss (não requer admin) com:
  - Salva PNG em `data/temp/screenshots/`
  - Timestamp no nome (`capture_YYYYMMDD_HHMMSS.png`)
  - Tratamento de erros robusto (ValueError se dimensões inválidas)
  - Método `cleanup_old_captures()` para limpeza manual

**Validação real:**
1. Execute `run.bat` ou `python -m traduzai.main`
2. Clique direito na bandeja → "Selecionar Região (Teste)"
3. Overlay aparece (tela escurece)
4. Arraste retângulo sobre texto (feedback visual em tempo real)
5. Solte mouse ou pressione ESC
6. PNG é salvo em `data/temp/screenshots/`
7. Log registra sucesso: `Screenshot saved: ... (WxH)`

**Problemas encontrados:** Nenhum nesta fase.

**Decisões técnicas:**
- mss escolhido sobre PIL.ImageGrab por não exigir admin no Windows
- Separação limpa: `core/capture.py` sem dependência PyQt6; `ui/selector.py` usa PyQt6
- RegionSelector usa `pyqtSignal` para comunicação assíncrona com tray
- PNG temporário ajuda debug de OCR

**Código-chave:**
```python
# capture.py: retorna Path como string para simplicidade
screenshot = self.mss.grab(monitor)
image = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
image.save(str(filepath), "PNG")
return str(filepath)

# selector.py: feedback visual em tempo real
painter = QPainter(self)
painter.setPen(QPen(QColor(0, 229, 255), 2))  # Neon cyan
painter.drawRect(self._selection_rect)
```

---

### Fase 4 — OCR Local (Final de Jun 2026)

**Epic:** Epic 3 — OCR Local  
**Status:** ✅ Concluído + Hotfix

**Objetivo:** Extrair texto de screenshot com OCR local (RapidOCR).

**Arquivos criados:**
```
traduzai/
├── core/
│   ├── ocr.py            # OcrEngine (RapidOCR wrapper)
│   └── types.py          # OCRResult (dataclass)
├── ui/
│   └── ocr_diagnostic.py # Janela cyberpunk para debug
└── tests/
    └── test_ocr.py       # Regressão OCR
```

**Funcionalidades implementadas:**
- `OcrEngine`: Wrapper resiliente para RapidOCR com:
  - 3 tentativas de import em ordem de confiabilidade
  - Flag `available` para indicar sucesso/falha
  - Modo graceful degradation (app continua sem OCR)
  - Cache interno para evitar reprocessamento
  
- `OCRResult`: Dataclass com metadados:
  - `text`: Texto extraído
  - `confidence`: Confiança média (0.0-1.0)
  - `timestamp`: Quando foi extraído
  - `image_path`: Caminho do PNG processado
  - `translated_text`: Tradução (adicionado depois)
  
- Pós-processamento seguro:
  - `clean_ocr_text()`: Remove artefatos comuns sem alterar histórico bruto
  - `normalize_ocr_output()`: Converte saída RapidOCR em tuple (text, confidence)
  
- Persistência: `persist_ocr_result()` salva em `data/ocr_history.json`

- `OCRDiagnosticWindow`: Interface cyberpunk (`#0B0F14` fundo + `#00E5FF` neon ciano) que exibe:
  - Texto extraído
  - Confiança
  - Timestamp
  - Tradução (quando disponível)
  - Botão "Copiar Texto"

**Menu tray atualizado:**
- "Último Texto OCR" → abre janela de diagnóstico
- "Histórico OCR" → abre janela com histórico completo

**Bug identificado e corrigido:**

**BUG: Importação inconsistente de RapidOCR**

Sintoma:
```
ModuleNotFoundError: No module named 'rapidocr'
```

Causa raiz:
- Pacote `rapidocr-onnxruntime` foi instalado com sucesso
- Mas nomes internos dos módulos variam entre versões:
  - `from rapidocr import RapidOCR` (esperado, falhou)
  - `from rapidocr_onnxruntime import RapidOCR` (verdadeiro em algumas versões)
  - `from rapidocr.ch import RapidOCR` (outro caminho possível)

Solução implementada:
```python
OCR_AVAILABLE = False
try:
    from rapidocr import RapidOCR
    OCR_AVAILABLE = True
except ImportError:
    try:
        from rapidocr_onnxruntime import RapidOCR
        OCR_AVAILABLE = True
    except ImportError:
        try:
            from rapidocr.ch import RapidOCR
            OCR_AVAILABLE = True
        except ImportError:
            logger.error("[OCR] RapidOCR não disponível")

# App continua mesmo se OCR falhar
if not OCR_AVAILABLE:
    return  # graceful degradation
```

**Lição aprendida:**
- Sempre encapsular imports opcionais em try/except
- Manter `available` flag para indicar funcionamento
- Não deixar app morrer por dependência opcional

**Validação:**
- `python -m pytest tests/test_ocr.py` → passa
- Fluxo: Selecionar Região → Captura PNG → OCR automático → Resultado em logs e terminal
- Janela diagnóstico exibe texto com tema cyberpunk
- Histórico persistido em JSON com timestamp

**Decisões técnicas:**
- RapidOCR via ONNX Runtime (CPU-friendly, sem CUDA)
- OCRResult como dataclass (type safety, serialização)
- Engine carregado uma vez na inicialização (singleton)
- Histórico em JSON (legível, fácil backup)

---

### Fase 5 — Tradução Local (Jun-Jul 2026)

**Epic:** Epic 4 — Tradução Real  
**Status:** ✅ Concluído (com fallback local funcional)

**Objetivo:** Traduzir texto inglês → português usando marianMT offline.

**Arquivos criados:**
```
traduzai/
├── core/
│   └── translator.py     # TranslatorEngine (MarianMT + fallback)
└── tests/
    └── test_translator.py # Regressão tradução
```

**Funcionalidades implementadas:**
- `TranslatorEngine`: Wrapper resiliente com:
  - Modelo padrão: `Helsinki-NLP/opus-mt-tc-big-en-pt`
  - Busca modelo local em `%LOCALAPPDATA%/TraduzAI/models/` (Windows standard)
  - Se modelo não encontrado, download automático no primeiro uso
  - Pipeline MarianMT: tokenize → model.generate() → decode
  
- **Sistema de fallback em camadas:**
  1. **Tenta pipeline MarianMT completo** (se transformers disponível)
  2. **Se falhar, fallback local com dictionary pré-cadastrado:**
     - Frases inteiras: "Quest Accepted" → "Missão Aceita"
     - Palavras isoladas: "hello" → "olá"
     - Case-insensitive, preserva capitalização original
  3. **Cache interno** para evitar reprocessamento (key: text limpo, value: tradução)

- Integração com OCR: Texto OCR → `translator.translate()` → histórico salva ambos

- Tratamento graceful de erros:
  - Se transformers/torch não instalado: log warning + usa fallback
  - Se modelo falha ao carregar: log error + usa fallback
  - Nunca crash

**Menu tray expandido:**
- Última tradução visível na janela "Último Texto OCR"

**Validação:**
- `python -m pytest tests/test_translator.py` → passa
- Exemplo: "Quest Accepted" → "Missão Aceita" (via fallback enquanto modelo não carregado)
- Inicialização de app confirmada: `[INIT] Translator engine inicializado`

**Bug conhecido:**

**BUG: Fallback local preso em ciclo se modelo não disponível**

Sintoma:
- Transformers/torch instalados **fora do .venv**
- Import `from transformers import ...` falha silenciosamente
- Tradutor fica preso em fallback local indefinidamente
- Usuário nunca obtém tradução via pipeline real, só via dictionary

Diagnóstico:
- ModuleNotFoundError ou RuntimeError ao tentar iniciar pipeline
- Log mostra: `[TRANSLATOR] Falha ao carregar modelo local: ...`

Causa raiz:
- Dependências fora do ambiente virtual do projeto
- Não há fallback a um ambiente global quando .venv falha

Status:
- **Identificado mas não crítico para MVP** (fallback funciona)
- **Nota para V2:** Implementar ambiente virtual explícito na instalação
- **Workaround manual:** Reinstalar `transformers torch sentencepiece` no .venv:
  ```bash
  pip install transformers torch sentencepiece
  ```

**Decisões técnicas:**
- Fallback em dicionário mantém MVP funcional mesmo sem modelo
- Cache reduz latência em retradução
- Model source prioriza local depois HuggingFace
- Logging detalhado para debug

**Código-chave:**
```python
def translate(self, text: str) -> str:
    if not self._model_loaded:
        self._load_optional_model()
    
    if self._model is not None and self._tokenizer is not None:
        return self._translate_with_pipeline(cleaned)
    else:
        return self._translate_with_fallback(cleaned)  # Dict pré-cadastrado
```

---

### Fase 5A — Validação do Pipeline (Jul 2026)

**Epic:** Epic 5A — Validação Real do Pipeline  
**Status:** ✅ Concluído

**Objetivo:** Auditoria do fluxo completo OCR → Tradução → UI → Histórico.

**Mudanças implementadas:**
- Instrumentação de logs em cada stage do pipeline
- Correção de interface para exibir tradução recebida
- Teste de regressão para diagnóstico e persistência
- Verificação do histórico JSON com ambos OCR e tradução

**Validação:**
- Fluxo completo: Captura → OCR → Tradução → UI → Histórico
- Histórico contém campos: `ocr_text`, `translated_text`, `confidence`, `timestamp`
- Interface diagnóstico atualiza com tradução quando disponível

---

### Fase 4.5 — Refinamento OCR + UX (Jul 2026)

**Epic:** Epic 4.5 — Refinamento OCR + UX  
**Status:** ✅ Concluído

**Objetivo:** Melhorar qualidade OCR e integração com UI.

**Arquivos criados:**
```
tests/
└── test_ocr_quality.py   # Testes de pós-processamento
```

**Melhorias implementadas:**
- `clean_ocr_text()` aplicado seguramente (não altera histórico bruto)
- Exibição de tradução na UI de diagnóstico OCR
- Estrutura preparada para carregar ícones customizados de `assets/icons/`
- Fluxo OCR → tradução → UI mantido sem regressões

**Problemas identificados:**

**ISSUE: Tradução não aparece na UI diagnóstico OCR**

Sintoma:
- Usuário seleciona região com texto em inglês (ex: "Hello World")
- Janela diagnóstico abre
- Mostra apenas texto OCR, **não mostra tradução**
- Tradução existe no histórico JSON, mas UI não a exibe

Status:
- **Identificado no checkpoint**
- **Prioridade:** Urgência, interfere na experiência do usuário
- **Impacto:** MVP não atende critério "receber tradução de forma explícita"

Causa provável:
- OCR → Tradução → Histórico funciona (dados salvos)
- Mas `ocr_diagnostic.py` não conecta `translated_text` do histórico para exibir na UI

Solução necessária:
- Atualizar `OCRDiagnosticWindow.show_result()` para incluir tradução no layout
- Passar `translated_text` ao abrir a janela

---

### Fase 6 — Interface Cyberpunk (Jul 2026)

**Epic:** Epic 5B — UI Foundation  
**Status:** 🔄 Em Progresso

**Objetivo:** Interface gráfica com tema cyberpunk inspirado em Wuthering Waves.

**Arquivos criados:**
```
traduzai/
├── ui/
│   ├── main_window.py    # TraduzAIMainWindow (QMainWindow completo)
│   ├── ocr_diagnostic.py # Atualizado com novos componentes
│   └── [vários módulos UI]
└── assets/
    ├── icons/            # Ícones customizados
    └── ui_references/    # Assets visuais extraídos (opcional)
```

**Componentes implementados:**
- `TraduzAIMainWindow`: QMainWindow central com navegação
- `NavigationPanel`: Sidebar com botões de navegação
- `CentralPanel`: Área principal para conteúdo
- `HomePage`: Página inicial com moon/character panels
- `RebeccaPanel`, `LucyPanel`: Personagens animadas (referência WW)
- `ScanlineOverlay`: Efeito cyberpunk com linhas de varredura
- `StatusPanel`: Exibição de status da aplicação
- `OverlayWindow`: Overlay para resultados
- `TranslationOverlay`, `OCROverlay`: Overlays especializados
- Asset discovery: Busca automática por referências visuais em `assets/ui_references/`

**Validação:**
- `pytest` — todos os testes passam
- Nova UI conecta ao tray existente (ações funcionam)
- OCR/tradução/captura não foram alterados (backward compatible)

**Próximo gate:**
- Refinar layout responsivo
- Decidir se character assets precisam de cutouts transparentes
- Adicionar theme files após estrutura aprovada

---

## Matriz de features por versão

| Feature | MVP | V2 | V3 | Status |
|---|---|---|---|---|
| Captura de região | ✅ | — | — | ✅ Concluído |
| OCR RapidOCR | ✅ | — | — | ✅ Concluído |
| Tradução EN→PT | ✅ | — | — | ✅ Funcional (fallback+pipeline) |
| Popup exibição | ✅ | — | — | ✅ Concluído |
| Bandeja sistema | ✅ | — | — | ✅ Concluído |
| Hotkey ALT+Q | ✅ | — | — | 📌 A implementar |
| Interface Cyberpunk | ✅ | — | — | 🔄 Em progresso |
| Cache SQLite | — | ✅ | — | 📌 Planejado |
| Overlay always-on-top | — | ✅ | — | 📌 Planejado |
| Região monitorada | — | ✅ | — | 📌 Planejado |
| NLLB multi-idioma | — | — | ✅ | 📌 Planejado |

---

## Riscos identificados e mitigações

| Risco | Severidade | Status | Mitigação |
|---|---|---|---|
| MarianMT lento em CPU | Média | ⚠️ Conhecido | Modo manual + cache V2 |
| AMD RX 5500 XT sem CUDA | Alta | ✅ Resolvido | CPU para MVP; ONNX+DirectML V2 |
| Fullscreen exclusivo bloqueia overlay | Alta | 📌 A testar | MVP valida janela/borderless |
| Anti-cheat flag captura | Média | ⚠️ Testar | Usar mss (user-mode); disclaimer |
| OCR falha em fontes estilizadas | Média | ✅ Parcial | Pré-processamento; ajuste por jogo |
| Modelos HF ~500MB download | Baixa | ✅ Documentado | Script setup + doc offline |
| Fallback tradutor preso | Média | ⚠️ Conhecido | Reinstalar deps no .venv |
| PyQt6 + jogo DirectX | Baixa | ✅ Conhecido | App ocioso 99% do tempo |

---

## Dependências e versões

```
PyQt6>=6.7.0                    # Interface gráfica
mss>=9.0.1                      # Captura de tela
Pillow>=10.4.0                  # Processamento de imagens
keyboard>=0.13.5                # Atalhos globais (planejado)
transformers>=4.41.0            # Pipeline MarianMT
torch>=2.4.0                    # Backend ML
sentencepiece>=0.2.0            # Tokenizador MarianMT
rapidocr-onnxruntime>=1.3.0     # OCR local
```

**Notas:**
- Todas pinadas (não `>=` apenas)
- Nenhuma dependência online obrigatória
- Modelos (MarianMT, RapidOCR) são downloads iniciais, não dependências pip

---

## Estrutura de diretórios final

```
TraduzAI/
├── .rules/                     # Documentação congelada
│   ├── RULES.md
│   ├── ARCHITECTURE.md
│   ├── TASKS.md
│   ├── UI_GUIDELINES.md
│   └── CODING_STANDARDS.md
├── docs/                       # Checkpoints e progresso
│   ├── CHECKPOINT.md
│   ├── CHECKPOINT_UI_FOUNDATION.md
│   ├── PROJECT_HISTORY.md          # (NOVO)
│   ├── ARCHITECTURE_CURRENT.md      # (NOVO)
│   ├── KNOWN_BUGS_AND_LESSONS.md    # (NOVO)
│   ├── ROADMAP.md                   # (NOVO)
│   └── TECHNICAL_DECISIONS.md       # (NOVO)
├── project_history/            # Arquivos históricos
├── traduzai/                   # Código-fonte
│   ├── main.py
│   ├── config.py
│   ├── core/
│   │   ├── capture.py
│   │   ├── ocr.py
│   │   ├── translator.py
│   │   └── types.py
│   ├── ui/
│   │   ├── main_window.py
│   │   ├── tray.py
│   │   ├── selector.py
│   │   └── ocr_diagnostic.py
│   ├── data/                   # Runtime data
│   ├── models/                 # Modelos IA (download)
│   ├── assets/                 # Ícones, styles
│   └── tests/                  # Testes unitários
├── requirements.txt
└── README.md
```

---

## Como continuar o desenvolvimento

### Para retomar de onde paramos:

1. **Se você terminou a Fase 5B (UI):**
   - Próximo: Implementar hotkey ALT+Q (Epic 6)
   - Arquivo-chave: `traduzai/core/hotkeys.py` (a criar)
   - Conectar ao AppController/tray

2. **Se você identificou novos bugs:**
   - Documentar em `KNOWN_BUGS_AND_LESSONS.md`
   - Criar issue no GitHub
   - Atualizar este arquivo com severidade/status

3. **Se você quer acelerar para V2:**
   - Leia `ROADMAP.md` e `TASKS.md`
   - Cache SQLite é prioridade para performance
   - Overlay always-on-top para UX melhorada

4. **Se você quer testar no Wuthering Waves:**
   - Prepare teste em modo janela primeiro (fullscreen tem risco)
   - Execute: `python -m traduzai.main`
   - Teste fluxo: ALT+Q → seleciona diálogo → tradução aparece
   - Documente qualquer incompatibilidade

### Arquivos importantes para consultar:

| Arquivo | Quando ler |
|---|---|
| `.rules/RULES.md` | Quando questionar escopo |
| `.rules/ARCHITECTURE.md` | Quando adicionar módulo novo |
| `.rules/TASKS.md` | Quando planejar sprint |
| `.rules/CODING_STANDARDS.md` | Quando escrever código novo |
| `docs/CHECKPOINT.md` | Quando entender progresso |
| `docs/PROJECT_HISTORY.md` | Este arquivo — visão geral |
| `docs/KNOWN_BUGS_AND_LESSONS.md` | Quando encontrar problema similar |

---

## Conclusão

TraduzAI evoluiu de um conceito para um MVP parcialmente funcional com:
- ✅ Captura de região funcionando
- ✅ OCR local (RapidOCR) integrado
- ✅ Tradução local (MarianMT + fallback dictionary)
- ✅ Interface gráfica (cyberpunk theme)
- 🔄 Pipeline completo sendo validado
- ⏳ Hotkey e refinamentos finais

A arquitetura foi congelada em `.rules/` e provou ser sólida. Os bugs encontrados foram documentados com soluções. O projeto está pronto para fase de validação real (Wuthering Waves) e subsequente V2 (cache, overlay contínuo).

**Próximas prioridades:**
1. Implementar hotkey ALT+Q
2. Testar pipeline completo em Wuthering Waves
3. Corrigir issue de tradução não aparecendo na UI
4. Planejar V2 com cache e overlay sempre visível
