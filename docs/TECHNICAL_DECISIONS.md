# TraduzAI — Decisões Técnicas e Arquiteturais

**Data:** Julho 2026  
**Escopo:** MVP (Fases 1-5B)  
**Tipo:** Log de decisões com contexto, alternativas avaliadas, trade-offs

---

## Resumo executivo

TraduzAI é resultado de decisões técnicas conscientes. Cada subsistema (OCR, tradução, UI, captura) foi escolhido após avaliar alternativas. Este documento registra decisão, motivo, trade-offs e quando reconsiderar.

---

## 1. Stack de linguagem: Python 3.12

**Decisão:** Use Python 3.12+ como linguagem principal.

**Alternativas avaliadas:**
- ✅ **Python 3.12** (escolhido)
- ❌ C# + .NET (tipo-safe, performance)
- ❌ Rust (performance, complexidade)
- ❌ Go (simples, menos libs ML)
- ❌ Node.js (JavaScript, overhead)

**Motivos:**
1. **Ecossistema ML maduro:** transformers, PyTorch, scikit-learn todos em Python
2. **Desenvolvimento rápido:** Prototipagem em horas vs dias (vs Rust/C++)
3. **Cross-platform:** Mesmo código Windows/Linux (vs C# que requer .NET)
4. **Comunidade:** Muitos tutoriais de OCR/tradução em Python
5. **Produtividade:** Um dev pode fazer MVP em ~2 semanas

**Trade-offs:**
- ❌ Performance 2-10x mais lenta que C++/Rust
- ❌ Binary maior (~50MB instalador vs ~5MB em Rust)
- ✅ Startup time aceitável (~2s vs 100ms Rust, but ok para app desktop)

**Quando reconsiderar:**
- Se performance de tradução for crítica (<100ms) → migrar core para Rust
- Se distribuição em Microsoft Store exigir .NET → considerar C#

---

## 2. Interface gráfica: PyQt6

**Decisão:** Use PyQt6 para UI desktop.

**Alternativas avaliadas:**
- ✅ **PyQt6** (escolhido)
- ❌ Tkinter (feio, limitado)
- ❌ PySimpleGUI (simpático, não profissional)
- ❌ wxPython (antigo, comunidade menor)
- ❌ Kivy (mobile-focused, desktop é afterthought)
- ❌ PySide6 (equivalente, mas PyQt mais documentado)

**Motivos:**
1. **Nativo Windows:** Integra bem com sistema operacional (menu, tray, etc)
2. **Tema cyberpunk possível:** QSS (estilos CSS-like) permite customização radical
3. **Maduro:** 20+ anos, usado em aplicações sérias
4. **Documentação:** Toneladas de exemplos, stackoverflow
5. **Widgets ricos:** SystemTrayIcon, OverlayWindow, etc já existem

**Trade-offs:**
- ❌ GPL licensing (v6 é LGPL, ok para comercial com caveat)
- ❌ Tamanho: 50+ MB em requirements (vs Tkinter ~1MB)
- ✅ Flexibilidade completa de customização

**Quando reconsiderar:**
- Se tema cyberpunk não funcionar → voltar a Tkinter simples
- Se distribuição comercial exigir MIT → migrar para wxPython/Kivy

---

## 3. OCR: RapidOCR com ONNX Runtime

**Decisão:** Use RapidOCR (pacote `rapidocr-onnxruntime`) para OCR local.

**Alternativas avaliadas:**
- ✅ **RapidOCR (ONNX)** (escolhido)
- ❌ Tesseract (lento, OCR apenas)
- ❌ PaddleOCR (maior, requer PyTorch)
- ❌ EasyOCR (bonito, mas 200+ MB models)
- ❌ Azure Vision API (online, pago)
- ❌ Google Vision (online, pago)
- ❌ Claude Vision (online, pago)

**Motivos:**
1. **Offline:** Nenhuma dependência online após download do modelo (~50MB)
2. **Rápido:** ONNX Runtime é otimizado para CPU (ideal AMD Ryzen 5800X)
3. **Leve:** Sem PyTorch como dependência (vs EasyOCR)
4. **Acurado:** Treinado em múltiplos idiomas, funciona bem para EN
5. **Sem admin:** mss usa user-mode (vs PrintScreen que precisa admin)

**Trade-offs:**
- ❌ Suporte a OCR contínuo limitado (problema anti-cheat)
- ❌ Sem contexto (não sabe se é legenda ou UI do jogo)
- ✅ Performance aceitável para manual trigger

**Quando reconsiderar:**
- Se precisar de OCR contínuo em V2 → migrar para PaddleOCR c/ diff de imagem
- Se anti-cheat flag OCR → voltar a manual typing (sem OCR)

---

## 4. Tradução: Helsinki-NLP MarianMT + Fallback Dictionary

**Decisão:** Use `Helsinki-NLP/opus-mt-tc-big-en-pt` como modelo padrão, com fallback em dicionário pré-cadastrado.

**Alternativas avaliadas:**
- ✅ **MarianMT + fallback dictionary** (escolhido)
- ❌ Google Translate API (online, pago)
- ❌ DeepL API (online, pago)
- ❌ NLLB-200 (maior, mais lento no MVP)
- ❌ Local LLM (Ollama, requer 6+ GB VRAM)
- ❌ Machine learning customizado (não há dados)

**Motivos:**
1. **Offline:** 100% local após download do modelo (~300MB)
2. **Especializado:** Treinado especificamente em tradução (vs NLLB genérica)
3. **Leve:** ~300MB vs NLLB-200 (~1GB)
4. **Pronto:** Modelo publicado, suportado por HuggingFace
5. **Fallback robusta:** Dictionary garante mínimo de funcionalidade mesmo sem modelo

**Trade-offs:**
- ❌ Lento em CPU: 2-3 segundos por frase (vs API ~500ms)
- ❌ Sem contexto (não sabe tone, não adapta por jogo)
- ✅ Funciona offline, sem API key, sem custo

**Quando reconsiderar:**
- Se performance crítica (<500ms) → migrar para NLLB-200 + ONNX Runtime + GPU (V2)
- Se contexto importante → treinar modelo customizado (V3)
- Se multi-idioma essencial → NLLB-200 em V3

---

## 5. Captura de tela: mss (não PyQt, não PrintScreen)

**Decisão:** Use biblioteca `mss` (não PyQt6 QScreen, não PrintScreen do Windows).

**Alternativas avaliadas:**
- ✅ **mss** (escolhido)
- ❌ PyQt6 QScreen.grabWindow() (funciona mas integrado à UI)
- ❌ PIL.ImageGrab() (requer admin, mais lento)
- ❌ Windows API SetupDI (complexo, C ctypes)

**Motivos:**
1. **User-mode:** Não requer admin, menos chance de anti-cheat flagging
2. **Multiplataforma:** Mesmo código Windows/Linux
3. **Simples:** API limpa (um método grab())
4. **Rápido:** Otimizado puro em C

**Trade-offs:**
- ❌ Pode ser flagged por anti-cheat em fullscreen exclusivo
- ✅ Funciona perfeitamente em janela/borderless
- ❌ Não suporta "copy to clipboard direto", precisa salvar PNG

**Quando reconsiderar:**
- Se Wuthering Waves em fullscreen bloqueia mss → voltar a QScreen + admin
- Se performance crítica → usar Windows API nativa via ctypes

---

## 6. Persistência de histórico: JSON (não SQLite, não CSV)

**Decisão:** Use JSON para histórico OCR/tradução no MVP. SQLite planejado para V2.

**Alternativas avaliadas:**
- ✅ **JSON** (MVP)
- ⏳ **SQLite** (planejado V2)
- ❌ CSV (sem estrutura para metadados aninhados)
- ❌ YAML (não fácil para dados históricos)
- ❌ XML (verboso)

**Motivos (MVP):**
1. **Simplicidade:** Array de objetos, fácil entender/debugar
2. **Humano-legível:** Abrir em editor de texto, ver dados
3. **Sem dependências:** JSON está em stdlib (json module)
4. **Backup fácil:** Copiar arquivo .json, pronto
5. **Sem overhead:** Arquivo pequeno (~100KB para 1000 entradas)

**Trade-offs (MVP):**
- ❌ Sem queries: buscar tradução específica requer carregar tudo em RAM
- ❌ Lenta para muitas entradas (1M+ items)
- ✅ Aceitável para MVP (~1000 históricos = 500KB)

**Por que SQLite em V2:**
- ✅ Queries rápidas (cache lookups instantâneo)
- ✅ Compressão melhor (mesmos dados em 50KB vs 100KB JSON)
- ✅ Transações (evita corrupção se crash durante salva)
- ✅ Clustering (agrupar por idioma, jogo, etc)

**Quando migrar:**
- Quando histórico > 50k entradas
- Quando precisa de queries (ex: "todas as traduções de hoje")
- Quando performance crítica

---

## 7. Estrutura de diretórios: `traduzai/` central

**Decisão:** Use `traduzai/` como diretório raiz do código (não `src/`, não `app/`).

**Alternativas avaliadas:**
- ✅ **traduzai/** (escolhido)
- ❌ src/ (padrão Java/Go)
- ❌ app/ (vago)
- ❌ lib/ (confunde com dependências)

**Motivos:**
1. **Nome do projeto:** Fácil de lembrar, coincide com `__init__.py`
2. **Import claro:** `from traduzai.core import ...` vs `from src.core import ...`
3. **Entrypoint:** `python -m traduzai.main` vs `python -m src.main`
4. **Tradição Python:** Maioria dos projetos usa nome do projeto como dir raiz

**Trade-offs:**
- ✅ Nenhum significativo

**Quando reconsiderar:**
- Se multi-package (ex: traduzai + traduclient) → usar src/ (pouco provável)

---

## 8. Logging: stdlib logging, não print()

**Decisão:** Use módulo `logging` da stdlib, não `print()`.

**Alternativas avaliadas:**
- ✅ **logging** (escolhido)
- ❌ print() (não persistido, sem levels)
- ❌ loguru (melhor, mas dependência extra)
- ❌ structlog (JSON estruturado, overhead)

**Motivos:**
1. **Stdlib:** Sem dependências adicionais
2. **Levels:** DEBUG, INFO, WARNING, ERROR, CRITICAL
3. **Arquivo + console:** Simultaneamente
4. **Filtering:** Silenciar módulos barulhentos
5. **Performance:** Lazy evaluation (`logger.debug(expensive())` não avalia se nível não DEBUG)

**Trade-offs:**
- ❌ Setup um pouco verboso (vs print() simples)
- ✅ Profissional, reutilizável

**Quando reconsiderar:**
- Se logs estruturados importantes (JSON) → migrar para loguru/structlog em V2

---

## 9. Type hints obrigatórios em `core/`, opcionais em `ui/`

**Decisão:** Exigir type hints em módulos `core/`, permitir em `ui/`.

**Alternativas avaliadas:**
- ✅ **Obrigatório core, opcional ui** (escolhido)
- ❌ Obrigatório tudo (mais rigoroso, mais verboso)
- ❌ Opcional tudo (menos rigor)

**Motivos:**
1. **core/ é lógica pura:** Type safety reduz bugs (OCR, tradução críticos)
2. **ui/ é mais fluido:** Qt widgets complexos, type hints podem ser verbosos
3. **Mypy:** `mypy traduzai/core` passa, ui pode ter Any
4. **Balance:** Rigor onde importa, flexibilidade onde precisa

**Trade-offs:**
- ✅ Melhor código quality/maintainability

**Quando reconsiderar:**
- Se bugs em ui/ aumentarem → exigir type hints em ui/ também

---

## 10. Configuração: config.py centralizado + config.json futuro

**Decisão:** MVP usa `config.py` com hardcoded defaults. V2 adiciona `data/config.json` para sobrescrita do usuário.

**Alternativas avaliadas:**
- ✅ **config.py + config.json futuro** (escolhido)
- ❌ Apenas config.json desde o início (arquivo faltando quebra app)
- ❌ Apenas hardcoded (sem customização)
- ❌ Environment variables (obscuro para desktop users)

**Motivos:**
1. **MVP simples:** Nenhum arquivo de config necessário para rodar
2. **Escalável:** config.json pode adicionar customizações sem quebrar defaults
3. **Type-safe:** Constantes em Python vs parsing JSON pode ter erros

**Trade-offs:**
- ❌ Dois lugares para ler config (code + JSON)
- ✅ Simples, funcional

**Quando reconsiderar:**
- V2: config.json obrigatório para hotkey customizável, timeout, etc

---

## 11. Separação UI/Core: core nunca importa PyQt6

**Decisão:** Arquitetura em camadas: `core/` é lógica pura (sem UI), `ui/` importa core.

**Alternativas avaliadas:**
- ✅ **Separação estrita** (escolhido)
- ❌ Misturado (lógica + UI no mesmo arquivo)
- ❌ MVC tradicional (mais overhead)

**Motivos:**
1. **Testabilidade:** core pode ser testado sem Qt (sem display)
2. **Reutilização:** core pode ser usado em CLI também
3. **Clareza:** Sem confusão entre lógica de negócio e apresentação

**Trade-offs:**
- ✅ Nenhum (arquitetura mais limpa)

**Quando reconsiderar:**
- Nunca, this is a golden rule

---

## 12. Tratamento de erros: Graceful degradation

**Decisão:** Aplicação não morre por falha em dependência opcional. Usa fallback gracioso.

**Alternativas avaliadas:**
- ✅ **Graceful degradation** (escolhido)
- ❌ Fail-fast (quebra, erro claro) — muito agressivo para desktop app

**Exemplos:**
1. **OCR falha** → App continua, sem OCR (usuário vê warning)
2. **MarianMT não instala** → Usa fallback dictionary
3. **Hotkey conflita** → Menu manual sempre disponível

**Motivos:**
1. **Desktop UX:** Usuário espera app "funcionar de alguma forma"
2. **Debugging fácil:** Vê que está em fallback nos logs
3. **Não catastrófico:** Fallback é degradado mas funcional

**Trade-offs:**
- ❌ Pode esconder bugs (usuário não sabe que está em fallback)
- ✅ App sempre roda

**Quando reconsiderar:**
- Se erro for realmente fatal (ex: disco cheio) → fail-fast apropriado

---

## 13. Tema visual: Cyberpunk / HUD futurista

**Decisão:** Inspirar-se em Wuthering Waves e Cyberpunk 2077 para UI/UX.

**Alternativas avaliadas:**
- ✅ **Cyberpunk** (escolhido)
- ❌ Material Design (genérico, enfadonho)
- ❌ iOS design (pouco relevante para Windows)
- ❌ Flat modern (muito genérico para jogo)

**Motivos:**
1. **Contexto:** Jogo alvo é Wuthering Waves (anime/sci-fi)
2. **Diferenciação:** Stands out vs tradutores genéricos
3. **Fun:** Dev e usuários apreciam estética radical

**Paleta:**
- Fundo: `#0B0F14` (preto profundo)
- Texto: `#00E5FF` (neon ciano, brilho máximo)
- Destaque: `#A855F7` (roxo)
- Secundário: `#0F7FFF` (azul)

**Trade-offs:**
- ❌ Pode ser muito para alguns (estética niche)
- ✅ Único, memorável

**Quando reconsiderar:**
- Se usuários reclamarem muito (unlikely) → tema alternativo em V2

---

## 14. Modelo de versão: 0.1.0 (semver)

**Decisão:** Use versionamento semântico (MAJOR.MINOR.PATCH).

**Alternativas avaliadas:**
- ✅ **SemVer: 0.1.0** (escolhido)
- ❌ Calendar versioning (2026.07)
- ❌ Sequencial (1, 2, 3, ...)

**Motivos:**
1. **Claro:** 0.1.0 = pré-release (não pronto para produção)
2. **Escalável:** 1.0.0 = release, 1.1.0 = features, 1.1.1 = bugfix
3. **Indústria padrão:** Maioria dos projetos usa SemVer

**Trade-offs:**
- ✅ Nenhum

---

## 15. Hotkey: ALT+Q (vs outras combinações)

**Decisão:** Use ALT+Q como hotkey padrão para ativar seleção de região.

**Alternativas avaliadas:**
- ✅ **ALT+Q** (escolhido)
- ❌ CTRL+SHIFT+Q (mão longe do mouse)
- ❌ ALT+Z (F1-F12, conflita com muitos jogos)
- ❌ WIN+T (WIN key pode não funcionar em jogos)

**Motivos:**
1. **Acessível:** Mão esquerda, pertinho
2. **Pouco conflito:** Q não é usado por muitos games (ALT+E, ALT+F mais comuns)
3. **Fácil lembrar:** Q = "Query" (perguntar o que significa texto)
4. **Configurável:** V2 permitirá customização

**Trade-offs:**
- ❌ Pode conflitar com alguns jogos (documentar)
- ✅ Aceitável, e customizável

**Quando reconsiderar:**
- Se Wuthering Waves usar ALT+Q nativo → mudar para ALT+E ou configurável

---

## 16. Popover timeout: 5 segundos

**Decisão:** Janela de resultado desaparece automaticamente após 5 segundos (customizável V2).

**Alternativas avaliadas:**
- ✅ **5 segundos** (escolhido)
- ❌ Sem timeout (janela persiste, clutters screen)
- ❌ 2 segundos (muito rápido, usuário não lê)
- ❌ 10 segundos (muito longo)

**Motivos:**
1. **Legibilidade:** Tempo suficiente para ler
2. **Limpar UI:** Não deixa lixo visual na tela
3. **Não intrusive:** Desaparece antes de irritar

**Trade-offs:**
- ❌ Usuário pode não ver se começou a ler depois (rare)
- ✅ Bom balance

**Quando reconsiderar:**
- V2: config.json permite customizar timeout

---

## 17. Deploy: Sem PyInstaller (ainda não)

**Decisão:** MVP distribui como código-fonte Python + dependências. Executável (.exe) planejado para V2.

**Alternativas avaliadas:**
- ✅ **Código-fonte** (MVP)
- ⏳ **PyInstaller** (planejado V2)
- ❌ Anaconda standalone (pesado, desnecessário)

**Motivos (MVP):**
1. **Simples:** Git clone, pip install, run
2. **Dev-friendly:** Debugar é easy
3. **Sem overhead:** PyInstaller adiciona 50+ MB

**Motivos (V2 PyInstaller):**
1. **Distribuição fácil:** Um arquivo .exe, sem Python instalado
2. **Microsoft Store:** Pode ser listado como app nativo
3. **Usuários não-tech:** Duplo-clique vs terminal

**Trade-offs:**
- MVP: usuário precisa Python 3.12 instalado
- V2: Binary grande (~100MB) vs source (~20MB)

---

## 18. Testing strategy: Unit tests + Manual checklist

**Decisão:** Unit tests para core/ (OCR, translator). Manual testes para UI.

**Alternativas avaliadas:**
- ✅ **Unit + Manual** (escolhido)
- ❌ Sem testes (risco alto)
- ❌ Só unit (UI não é testada)
- ❌ Só manual (lento, inconsistente)

**Implementado:**
- Unit tests: `tests/test_ocr.py`, `tests/test_translator.py`, etc
- Pytest framework
- Coverage: core/ 80%+, ui/ 20% (manual)
- Manual checklist em CHECKPOINT.md

**Trade-offs:**
- ❌ UI testing é tedioso (não automatizado)
- ✅ Core é robust, UI é verificado manualmente

**Quando reconsiderar:**
- Se bugs em UI crescerem → adicionar Selenium/PyTest-Qt

---

## 19. Documentação: Markdown em `.rules/` + docs/

**Decisão:** Documentação congelada em `.rules/` (RULES.md, ARCHITECTURE.md, etc). Checkpoints em `docs/`.

**Alternativas avaliadas:**
- ✅ **Markdown em .rules/ + docs/** (escolhido)
- ❌ Docstrings Python (não substitui design doc)
- ❌ Wiki externa (GitHub wiki, Notion)

**Motivos:**
1. **Versionado:** Histórico de mudanças com Git
2. **Offline:** Funciona sem internet
3. **Colaborativo:** Fácil mergear docs
4. **Claro:** `.rules/` é congelado (não muda), `docs/` é progressivo

**Trade-offs:**
- ✅ Nenhum significativo

---

## 20. Hardware target: AMD Ryzen 7 5800X + RX 5500 XT

**Decisão:** Otimize para CPU Ryzen 7 5800X (margem AMD RX 5500 XT). Fallback para CPU se GPU falha.

**Alternativas avaliadas:**
- ✅ **AMD Ryzen 7 5800X (CPU MVP, GPU V2)** (escolhido)
- ❌ NVIDIA CUDA (não suportado no hardware alvo)
- ❌ Intel (não alvo específico)

**Motivos:**
1. **Hardware real:** Usuário tem essa máquina
2. **CPU poderoso:** Ryzen 5800X tem 8 cores, suficiente para MarianMT
3. **Graceful fallback:** Se GPU falha, CPU é fallback OK (2-3s latência aceitável)

**Implicações:**
- MVP: ignore GPU (use CPU sempre)
- V2: integrar DirectML para AMD GPU aceleração

**Trade-offs:**
- ❌ Não otimizado para outras máquinas
- ✅ Funciona bem em alvo

---

## 21. Inspiração de produto: Lookupper Screen Translator

**Decisão:** TraduzAI é reimplementação gratuita/open do Lookupper, não cópia.

**Análise:**
- Lookupper: Microsoft Store, pago
- TraduzAI: Gratuito, offline-first, tema customizável
- Diferença: Código aberto, para desenvolvedores/hackers

**Trade-offs:**
- ✅ Legal (reimplementação é ok)
- ✅ Niche: oferece alternativa gratuita

---

## Matriz de decisões

| # | Decisão | MVP | V2 | V3 | Revisão |
|---|---|---|---|---|---|
| 1 | Python 3.12 | ✅ | — | — | Apenas se perf crítica |
| 2 | PyQt6 | ✅ | — | — | Nunca, golden rule |
| 3 | RapidOCR | ✅ | upgrade | — | Se anti-cheat bloquear |
| 4 | MarianMT | ✅ | ONNX GPU | NLLB | Agora é OK |
| 5 | mss captura | ✅ | — | — | Se fullscreen bloqueado |
| 6 | JSON histórico | ✅ | SQLite | — | Em 50k+ entradas |
| 7 | traduzai/ dir | ✅ | — | — | Nunca |
| 8 | logging stdlib | ✅ | — | loguru? | Agora é OK |
| 9 | Type hints core | ✅ | — | — | Nunca |
| 10 | config.py | ✅ | config.json | — | Agora é OK |
| 11 | UI/Core sep | ✅ | — | — | Nunca, golden rule |
| 12 | Graceful deg | ✅ | — | — | Nunca |
| 13 | Cyberpunk | ✅ | — | — | Se feedback neg |
| 14 | SemVer | ✅ | — | — | Nunca |
| 15 | ALT+Q hotkey | ⏳ | configurable | — | Se conflita |
| 16 | 5s timeout | ✅ | configurable | — | Agora é OK |
| 17 | Src code dist | ✅ | PyInstaller | — | Para distribuição |
| 18 | Unit + Manual | ✅ | + UI test | — | Se bugs crescerem |
| 19 | Markdown docs | ✅ | — | — | Nunca |
| 20 | AMD hardware | ✅ | AMD GPU V2 | — | Agora é OK |
| 21 | Lookupper insp | ✅ | — | — | Nunca |

---

## Próximas decisões (V2)

1. **SQLite cache:** Quando migrar JSON → SQLite?
2. **ONNX+DirectML:** Quando e como migrar transformers?
3. **Hotkey manager:** Qual biblioteca? (keyboard vs pynput)
4. **Monitoramento região:** Vale o risco anti-cheat?
5. **Distribuição:** PyInstaller, NSIS installer, Microsoft Store?

---

## Princípios que guiam decisões

1. **Funcionar > Perfeição:** MVP imperfeitamente funcional > perfeito planejado
2. **Offline-first:** Nada online obrigatório
3. **Local-first:** Nada na nuvem, dados do usuário local
4. **Graceful:** App degrada graciosamente, não morre
5. **Type-safe core:** Lógica é robusta, UI pode ser flexível
6. **Documentado:** Cada decisão registrada com alternativas

---

## Conclusão

TraduzAI é resultado de decisões conscientes, não acidentes. Cada escolha (Python, PyQt6, RapidOCR, MarianMT, AMD-first, Markdown docs) foi avaliada em contexto.

Estes princípios guiam V2:
- Performance via cache + GPU (SQLite, ONNX+DirectML)
- UX via customização + overlay (config.json, hotkey manager, overlay always-on-top)
- Qualidade via testes + docs (PT tests, CHECKPOINT.md)

Quando face com nova decisão, releia este documento e mantenha coerência com princípios.
