# TraduzAI — Roadmap (MVP, V2, V3)

**Última atualização:** Julho 2026  
**Status geral:** MVP 71% concluído, V2 planejado, V3 conceitual

---

## Resumo visual

```
MVP (Agora)          V2 (Próximo)         V3 (Futuro)
───────────          ────────────         ──────────
[████████░]          [░░░░░░░░░░]         [░░░░░░░░░░]
  71% done             0% done              0% done

7/10 epics           3 epics              2 epics
completos            planejados           visão
```

---

## MVP — Versão Mínima Viável (Agora)

**Objetivo:** Demonstrar pipeline completo OCR → Tradução em Wuthering Waves.

**Target release:** Julho 2026 (após validação)

### Status por Epic

#### Epic 0 — Fundação ✅ CONCLUÍDO

- [x] Estrutura de pastas `traduzai/`
- [x] Entry point em `main.py`
- [x] Configuração centralizada em `config.py`
- [x] Sistema de logging em `data/traduzai.log`
- [x] Requirements pinado em `requirements.txt`

**Critério de aceite:** ✅ App inicia, log registra inicialização

---

#### Epic 1 — Bandeja do Sistema ✅ CONCLUÍDO

- [x] QSystemTrayIcon na bandeja
- [x] Menu de contexto com "Abrir" e "Sair"
- [x] App roda em background quando minimizado
- [x] Encerramento correto pelo menu

**Critério de aceite:** ✅ Ícone aparece, menu funciona, app continua rodando

---

#### Epic 2 — Seleção de Região + Captura ✅ CONCLUÍDO

- [x] Overlay fullscreen transparente (RegionSelector)
- [x] Drag com feedback visual (retângulo neon ciano)
- [x] ESC para cancelar
- [x] Captura via mss (ScreenCapture)
- [x] Salva PNG com timestamp em `data/temp/screenshots/`

**Critério de aceite:** ✅ ALT+Q (manual) → seleciona → PNG salvo corretamente

---

#### Epic 3 — OCR Local ✅ CONCLUÍDO (+ Hotfix)

- [x] Integrar RapidOCR
- [x] 3 tentativas de import (múltiplos caminhos)
- [x] Graceful degradation se RapidOCR falha
- [x] Pós-processamento `clean_ocr_text()`
- [x] Persistência em `data/ocr_history.json`
- [x] Janela de diagnóstico com tema cyberpunk
- [x] Menu "Último Texto OCR"
- [x] Menu "Histórico OCR"

**Hotfix aplicado:**
- Importação inconsistente de RapidOCR → Resolvido com múltiplas tentativas

**Critério de aceite:** ✅ PNG de legenda → texto extraído visível no UI

---

#### Epic 4 — Tradução Local ✅ CONCLUÍDO

- [x] Integrar MarianMT `Helsinki-NLP/opus-mt-tc-big-en-pt`
- [x] Busca modelo local em `%LOCALAPPDATA%/TraduzAI/models/`
- [x] Pipeline transformers + torch (se disponível)
- [x] Fallback dictionary local (~20 frases comuns)
- [x] Cache em memória para retradução
- [x] Integração com OCR (salva ambos em histórico)

**Fallback layer:**
- Frases inteiras: "Quest Accepted" → "Missão Aceita"
- Palavras: "hello" → "olá"
- Retorna original se sem match

**Critério de aceite:** ✅ "Quest Accepted" → "Missão Aceita"

---

#### Epic 5A — Validação do Pipeline ✅ CONCLUÍDO

- [x] Auditoria OCR → Tradução → UI → Histórico
- [x] Instrumentação de logs em cada estágio
- [x] Testes de regressão para persistência
- [x] Validação de dados em histórico JSON

**Critério de aceite:** ✅ Pipeline completo funciona sem erros

---

#### Epic 4.5 — Refinamento OCR + UX ✅ CONCLUÍDO

- [x] Pós-processamento seguro de OCR
- [x] Estrutura de assets customizados
- [x] Testes de qualidade OCR
- [x] Preparação para carregar ícones

**Critério de aceite:** ✅ OCR mais legível, assets prontos

---

#### Epic 5B — Interface Cyberpunk 🔄 EM PROGRESSO (80%)

- [x] QMainWindow principal
- [x] NavigationPanel com botões
- [x] HomePage com lua e painéis de personagem
- [x] ScanlineOverlay (efeito visual)
- [x] Componentes modularizados
- [ ] Responsive layout refinado
- [ ] Decision: cutouts transparentes em assets?
- [ ] Theme files finalizados

**Critério de aceite:** Layout responsivo, visual coerente

---

#### Epic 6 — Hotkey ALT+Q ⏳ BLOQUEADO

- [ ] `HotkeyManager` classe para registrar ALT+Q global
- [ ] Biblioteca: `keyboard` ou `pynput`
- [ ] Integração com AppController
- [ ] Menu manual como fallback
- [ ] Teste em Wuthering Waves

**Bloqueador:** Epic 5B deve estar mais adiantada  
**Critério de aceite:** ALT+Q ativa seleção de região sem menu

---

#### Epic 7 — Validação Wuthering Waves ⏳ À FAZER

- [ ] Teste completo do pipeline em Wuthering Waves
- [ ] Teste em modo janela
- [ ] Teste em modo borderless
- [ ] Documentação de limitações (fullscreen exclusivo)
- [ ] Performance: tradução < 5 segundos
- [ ] Screenshot de exemplo

**Critério de aceite:** Pipeline funciona em Wuthering Waves, usuário consegue traduzir diálogos

---

### Resumo MVP

| Epic | Objetivo | Status |
|---|---|---|
| 0 | Fundação | ✅ 100% |
| 1 | Bandeja | ✅ 100% |
| 2 | Seleção + Captura | ✅ 100% |
| 3 | OCR | ✅ 100% |
| 4 | Tradução | ✅ 100% |
| 5A | Validação pipeline | ✅ 100% |
| 4.5 | Refinamento OCR | ✅ 100% |
| 5B | UI Cyberpunk | 🔄 80% |
| 6 | Hotkey ALT+Q | ⏳ 0% |
| 7 | Validação WW | ⏳ 0% |

**MVP Completado:** 7/10 epics (70%)  
**MVP Bloqueado:** 2/10 epics (aguardando 5B finalizar)  
**MVP Faltando testes:** 1/10 epic (validação real)

---

## V2 — Versão 2 (Próximo)

**Objetivo:** Performance, UX melhorada, cache persistente, overlay sempre visível.

**Target:** Q4 2026 ou início 2027 (após MVP validado)

**Escopo técnico:** ~3-4 semanas de desenvolvimento

### Features

#### Cache SQLite

- **Arquivo:** `traduzai/core/cache.py`
- **Banco:** `data/cache.db`
- **Benefício:** Tradução de palavra/frase memorizada retorna em <100ms vs 2s
- **Implementação:** Wrapper ao redor de `TranslatorEngine`
- **Table schema:**
  ```sql
  CREATE TABLE translation_cache (
      id INTEGER PRIMARY KEY,
      source_text TEXT UNIQUE,
      target_text TEXT,
      created_at DATETIME,
      accessed_count INTEGER DEFAULT 1
  );
  ```

#### Overlay Always-On-Top

- **Arquivo:** `traduzai/ui/overlay_always_on_top.py`
- **Conceito:** HUD permanente (pequeno) no canto da tela
- **Features:**
  - Clique direito para opções
  - Drag para mover
  - Redimensionável
  - Auto-hide em inatividade
  - Mouse-over regions → auto-translate

#### Monitoramento de Região (Beta)

- **Arquivo:** `traduzai/core/region_monitor.py`
- **Conceito:** CTRL+ALT+T registra região → verifica mudanças a cada N segundos
- **Features:**
  - Captura periódica (ajustável)
  - Diff de imagem para detectar mudança
  - Se mudança detectada → OCR automático
  - **Nota:** Risco anti-cheat, documentar bem
- **Performance:** Processamento em thread background

#### Aceleração AMD via ONNX + DirectML

- **Arquivo:** `traduzai/core/translator_onnx.py`
- **Mudança:** Migrar MarianMT para ONNX Runtime
- **Benefício:** Suporta DirectML (AMD no Windows)
- **Performance esperada:** 2-3s (CPU) → 0.5-1s (GPU AMD)
- **Fallback:** CPU se DirectML falha

#### Hotkey Global Configurável

- **Arquivo:** `traduzai/core/hotkeys.py`
- **Config:** `data/config.json`
- **Features:**
  - Não é ALT+Q fixo
  - Usuário escolhe em settings
  - Testa disponibilidade (conflitos com jogo)

#### Settings Dialog

- **Arquivo:** `traduzai/ui/settings_dialog.py`
- **Opções:**
  - Hotkey customizável
  - Tempo popup (atualmente 5s)
  - GPU aceleração on/off
  - Auto-clear histórico (dias)
  - Linguagem do jogo (para OCR)

### Nova arquitetura esperada

```
├── traduzai/
│   ├── core/
│   │   ├── cache.py          # ✨ NEW
│   │   ├── region_monitor.py # ✨ NEW
│   │   ├── translator_onnx.py # ✨ UPDATED
│   │   ├── hotkeys.py        # ✨ NEW
│   │   └── ...
│   ├── ui/
│   │   ├── settings_dialog.py # ✨ NEW
│   │   ├── overlay_always_on_top.py # ✨ NEW
│   │   └── ...
│   └── data/
│       ├── cache.db          # ✨ NEW
│       ├── config.json       # ✨ EXPANDED
│       └── ...
```

### Epics V2

#### Epic V2.1 — Cache Persistente

- [ ] SQLite schema
- [ ] `TranslationCache` class
- [ ] Integração com `TranslatorEngine`
- [ ] CLI para gerenciar cache
- [ ] Auto-cleanup de entradas antigas

**Benefício:** Retradução instantânea (performance jump)

#### Epic V2.2 — Overlay Always-On-Top

- [ ] `OverlayAlwaysOnTop` widget
- [ ] Positioning/dragging
- [ ] Auto-hide logic
- [ ] Settings para posição/tamanho
- [ ] Integração com hotkey

**Benefício:** UX smoothness (não precisa voltar menu tray)

#### Epic V2.3 — Monitoramento de Região

- [ ] `RegionMonitor` class
- [ ] Image diff algorithm
- [ ] Background thread
- [ ] Menu "Monitorar Região"
- [ ] Anti-cheat disclaimer

**Risco:** Anti-cheat pode flag OCR contínuo  
**Mitigação:** Documentar, oferecer opt-in

#### Epic V2.4 — Aceleração AMD

- [ ] Converter MarianMT para ONNX
- [ ] ONNX Runtime + DirectML
- [ ] Provider selection logic
- [ ] Fallback a CPU
- [ ] Performance benchmarks

**Benefício:** Tradução 2-3x mais rápida em GPU AMD

#### Epic V2.5 — Settings e Hotkeys

- [ ] Settings dialog
- [ ] `HotkeyManager` completo
- [ ] Config JSON persistido
- [ ] Validação de conflitos
- [ ] Teste em Wuthering Waves

**Benefício:** Customização, menos conflicts

---

## V3 — Versão 3 (Futuro)

**Objetivo:** Multi-idioma, detecção automática, IA contextual.

**Target:** 2027+ (visionário)

### Features aspiracionais

#### NLLB-200 Multi-idioma

- **Modelo:** Facebook NLLB-200 distilled
- **Suporte:** >200 idiomas
- **Benefício:** Não só EN→PT, mas JP→PT, CN→PT, KR→PT
- **Trade-off:** Modelo maior (~1GB vs 300MB MarianMT)

#### Detecção Automática de Idioma

- **Biblioteca:** `langdetect` ou `textblob`
- **Lógica:** OCR → detect idioma → route para modelo correto
- **Benefício:** Usuário não escolhe idioma

#### IA Contextual com LLM Local

- **Modelo:** NLLB com prompting local (Ollama/LLaMA)
- **Conceito:** "Este é um diálogo de jogo RPG, traduza mantendo tom épico"
- **Benefício:** Tradução mais natural, ajuste por contexto
- **Risco:** Latência, requer >6GB VRAM

#### OCR com Detecção de Fonte

- **Técnica:** Pré-processamento adaptativo por tipo de fonte
- **Benefício:** Melhor OCR em fontes estilizadas (anime)
- **Implementação:** Treinar modelo lightweight de classificação de fonte

#### Armazenamento em Nuvem (Opcional)

- **Síncrona:** Histórico para múltiplas máquinas
- **Privacidade:** Opcional, E2E se habilitado
- **Serviço:** AWS S3 / Nextcloud / self-hosted

---

## Marcos importantes

### MVP Gate (Julho 2026)

- [ ] Epic 5B finalizado (UI coerente)
- [ ] Epic 6 implementado (hotkey ALT+Q)
- [ ] Epic 7 validado (funciona em Wuthering Waves)
- [ ] Issue #3 corrigido (tradução aparece em UI)
- [ ] Documentação completa (PROJECT_HISTORY.md, etc)

**Decision point:** Proceder para V2 ou adicionar features?

### V2 Gate (Q4 2026)

- [ ] Cache SQLite implementado
- [ ] Overlay always-on-top funcional
- [ ] AMD GPU aceleração pronta
- [ ] Settings dialog integrado
- [ ] Performance: legenda traduzida <1s (vs 2-3s MVP)

**Decision point:** Qualidade aceitável para release público?

### V3 Conceitual (2027+)

- Exploração de multi-idioma
- IA contextual (Ollama)
- Armazenamento nuvem
- Empacotamento (PyInstaller)
- Distribuição (GitHub releases, Microsoft Store?)

---

## Priorização técnica

### Critical path MVP → V2

```
MVP (atual)
    ↓
[Fix Issue #3: UI tradução]  ← BLOCKER
    ↓
Validate Wuthering Waves
    ↓
Cache SQLite (V2.1)          ← Maior impacto performance
    ↓
Hotkey global robusta (V2.5)
    ↓
Overlay always-on-top (V2.2) ← UX improvement
    ↓
AMD GPU acceleration (V2.4)
    ↓
Monitoramento região (V2.3)  ← Risco anti-cheat, menor prioridade
```

### Pré-requisitos V3

- MVP + V2 estáveis
- Usuários demandando multi-idioma
- Modelo NLLB-200 distilled pronto
- Tempo para pesquisa de IA contextual

---

## Estimativas de esforço

| Fase | Features | Effort | Timeline |
|---|---|---|---|
| MVP | 7 epics | 40h | ✅ Julho |
| V2.1 | Cache | 8h | ~1 semana |
| V2.2 | Overlay | 12h | ~2 semanas |
| V2.3 | Monitoramento | 16h | ~2-3 semanas |
| V2.4 | GPU AMD | 20h | ~3 semanas |
| V2.5 | Settings | 10h | ~1-2 semanas |
| **V2 Total** | **5 epics** | **~66h** | **~6-8 semanas** |
| V3 | Multi-idioma + IA | TBD | **6+ meses** |

Notas:
- Estimates assumem MVP estável
- Não incluem testing manual
- Buffer de 20% recomendado
- Bloqueadores podem atrasar (hardware, dependências)

---

## Métricas de sucesso

### MVP

- [ ] Pipeline OCR → Tradução → UI funciona
- [ ] Latência < 5 segundos por legenda
- [ ] Zero crashes não esperados
- [ ] Wuthering Waves: usuário consegue traduzir diálogos
- [ ] Documentação completa (este arquivo + PROJECT_HISTORY, etc)

### V2

- [ ] Latência cache hit < 100ms
- [ ] GPU AMD: latência < 1 segundo
- [ ] Settings dialog salva preferências
- [ ] Monitoramento región sem falsos positivos
- [ ] Compatibilidade com 3+ versões de PyTorch

### V3

- [ ] Suporte a 10+ idiomas (NLLB)
- [ ] Detecção idioma automática (>90% acurácia)
- [ ] Contexto adaptativo (teste user satisfaction)
- [ ] <50MB memória overhead (vs 200MB MVP)

---

## Dependências externas

### MVP (críticas)

- [x] PyQt6 6.7+
- [x] RapidOCR 1.3+
- [x] MarianMT via HuggingFace
- [x] transformers 4.41+
- [x] torch 2.4+

### V2 (adições)

- [ ] ONNX Runtime
- [ ] DirectML (Windows driver)
- [ ] SQLite (stdlib, já incluído)

### V3 (especulativo)

- [ ] Facebook NLLB-200
- [ ] Ollama (optional, local LLM)
- [ ] langdetect
- [ ] AWS SDK (optional, cloud)

---

## Riscos por fase

### MVP

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| AMD GPU sem CUDA | Alta | Alto | Use CPU MVP, GPU V2 |
| Fullscreen bloqueado | Média | Médio | Teste janela/borderless primeiro |
| Anti-cheat flagging | Média | Alto | OCR manual, doc disclaimer |
| MarianMT lento | Baixa | Médio | Cache V2, frases curtas |

### V2

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| ONNX Runtime incomp | Baixa | Médio | Fallback PyTorch CPU |
| DirectML não funciona | Média | Médio | CPU fallback |
| DBCorruption | Muito baixa | Alto | Backup JSON periódico |
| Conflito hotkey | Média | Médio | Config customizável, teste |

---

## Conclusão

TraduzAI tem roadmap claro:
- **MVP:** 71% concluído, faltam hotkey + validação real
- **V2:** 5 features de impacto, 6-8 semanas
- **V3:** Visão futurista, multi-idioma + IA contextual

Sucesso dependente de:
1. Corrigir Issue #3 (UI tradução) urgentemente
2. Validar em Wuthering Waves realmente funciona
3. Planejar V2 com foco em performance (cache, GPU)
4. Manter qualidade de código (logging, error handling)

Próximo checkpoint: Agosto 2026 (MVP validado + roadmap V2 priorizado).
