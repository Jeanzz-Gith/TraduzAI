# TraduzAI — Regras do Produto

Documento normativo. Detalhes técnicos em [ARCHITECTURE.md](./ARCHITECTURE.md). Backlog em [TASKS.md](./TASKS.md).

---

## Projeto

**Nome:** TraduzAI

**Objetivo:** Aplicativo desktop para Windows que traduz textos exibidos na tela de jogos, aplicativos e navegadores usando OCR local e tradução local por IA.

**Referência de produto:** Lookupper — Screen Translator & Dictionary (Microsoft Store). O TraduzAI é alternativa gratuita, 100% local e offline.

**Público-alvo:** Jogadores brasileiros que não dominam inglês (ex.: Wuthering Waves, Genshin, visual novels).

---

## Restrições absolutas

- **Offline** após download inicial dos modelos de IA.
- **Sem** APIs pagas, assinaturas ou serviços online obrigatórios.
- **Sem** OCR ou monitoramento contínuo da tela no MVP.
- **Sem** tradução automática em tempo real no MVP.
- Toda funcionalidade principal deve funcionar sem internet.

---

## Filosofia

Prioridades, em ordem:

1. Funcionar.
2. Ser leve.
3. Ser local/offline.
4. Ser simples.
5. Ter boa arquitetura.

Primeiro fazer funcionar. Depois refinar visual e performance.

---

## Hardware alvo (referência)

| Componente | Spec confirmada |
|---|---|
| CPU | AMD Ryzen 7 5800X |
| GPU | AMD RX 5500 XT 8GB VRAM |
| RAM | 32GB |

**Implicação:** MarianMT via PyTorch+CUDA **não** acelera na RX 5500 XT no Windows. MVP usa **CPU** para tradução. Ver [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## Fluxo MVP — Wuthering Waves

O MVP prioriza simplicidade, estabilidade e baixo consumo.

1. TraduzAI inicia com o Windows ou manualmente.
2. Programa permanece na bandeja do sistema.
3. Usuário abre Wuthering Waves normalmente.
4. Ao encontrar texto em inglês, pressiona **ALT + Q**.
5. Camada transparente de seleção aparece sobre a tela.
6. Usuário seleciona manualmente a região com o texto.
7. Programa captura **apenas** a área selecionada.
8. OCR local extrai o texto.
9. Tradutor local converte para português.
10. Popup discreto exibe a tradução.
11. Popup desaparece automaticamente após alguns segundos.

---

## Requisitos do MVP

- Não monitorar a tela continuamente.
- Não executar OCR em segundo plano sem solicitação do usuário.
- Não utilizar APIs online.
- Não exigir internet após instalação inicial dos modelos.
- Priorizar baixo uso de CPU e RAM durante o jogo.
- Funcionar em modo janela e janela sem bordas; fullscreen é objetivo futuro.

---

## Fora de escopo do MVP

- Overlay permanente.
- Tradução automática em tempo real.
- Monitoramento contínuo de regiões.
- Detecção automática de caixas de diálogo.
- Suporte a múltiplos idiomas além do inglês → português.

Itens acima entram em V2 ou V3. Ver [TASKS.md](./TASKS.md).

---

## Critério de sucesso do MVP

Durante uma sessão de Wuthering Waves, o usuário consegue:

- Pressionar **ALT + Q**
- Selecionar uma caixa de diálogo
- Receber a tradução em português em **menos de 5 segundos**
- Continuar jogando **sem trocar de janela**

---

## Stack permitida

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.12+ |
| Interface | PyQt6 |
| OCR | RapidOCR (ONNX) |
| Captura | mss |
| Imagens | Pillow |
| Atalhos globais | keyboard ou pynput |
| Tradução | Transformers + MarianMT (`Helsinki-NLP/opus-mt-en-pt`) |
| Persistência (V2) | SQLite |
| Empacotamento (futuro) | PyInstaller |

---

## Stack proibida

- Electron, Node.js, React, Vue, Angular
- Serviços pagos ou APIs obrigatórias de terceiros
- Dependências desnecessárias fora da stack permitida

---

## Estrutura de diretórios

Definida em [ARCHITECTURE.md](./ARCHITECTURE.md). Resumo:

```
traduzai/
├── main.py
├── config.py
├── core/       # capture, ocr, translator, hotkeys, cache (V2)
├── ui/         # tray, popup, selector
├── data/
├── models/
├── assets/
└── tests/
```

---

## Ordem de implementação

| Fase | Escopo | Versão |
|---|---|---|
| Fundação | Estrutura, logs, config | MVP |
| Seleção + captura | Overlay, screenshot região | MVP |
| OCR | RapidOCR | MVP |
| Tradução | MarianMT en→pt | MVP |
| Popup | Exibição tradução | MVP |
| Bandeja | System tray | MVP |
| Hotkey + pipeline | ALT+Q end-to-end | MVP |
| Teste Wuthering Waves | Validação real | MVP |
| Cache SQLite | Retradução instantânea | V2 |
| Overlay always-on-top | HUD sobre jogo | V2 |
| Região monitorada | Semi-automático | V2 |
| NLLB multi-idioma | JP/CN/KR → PT | V3 |

Detalhes e critérios de aceite em [TASKS.md](./TASKS.md).

---

## Requisitos de performance

- Aplicação **ociosa** quando não está em uso (sem loops, sem polling agressivo).
- OCR e tradução **somente** após ALT+Q + seleção.
- Modelos carregados **uma vez** na inicialização (não recarregar por tradução).
- Meta: legenda curta traduzida em **< 5 segundos** no hardware alvo.

---

## Tratamento de erros

- Capturar exceções em fronteiras (OCR, tradução, captura).
- Registrar em log (`data/traduzai.log`).
- Exibir mensagem amigável ao usuário quando aplicável.
- Aplicação **não** deve encerrar inesperadamente.

Padrões de código em [CODING_STANDARDS.md](./CODING_STANDARDS.md).

---

## Identidade visual

Tema cyberpunk / HUD futurista. Detalhes completos em [UI_GUIDELINES.md](./UI_GUIDELINES.md).

---

## Documentos relacionados

| Arquivo | Conteúdo |
|---|---|
| [ARCHITECTURE.md](./ARCHITECTURE.md) | Módulos, classes, fluxos, riscos técnicos |
| [TASKS.md](./TASKS.md) | Backlog MVP → V3 com critérios de aceite |
| [UI_GUIDELINES.md](./UI_GUIDELINES.md) | Paleta, QSS, componentes |
| [CODING_STANDARDS.md](./CODING_STANDARDS.md) | Padrões Python, logs, testes |

---

## Objetivo final (visão completa)

Alternativa gratuita ao Lookupper com:

- OCR local
- Tradução local
- Sem internet / mensalidade / login
- Atalho global
- Popup discreto
- Cache local (V2)
- Overlay opcional (V2)
- Compatibilidade com jogos

**Segredo do MVP:** provar primeiro o ciclo **capturar → OCR → traduzir → exibir** no Wuthering Waves. Todo o resto vem depois.
