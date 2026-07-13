# TraduzAI — Diretrizes Visuais e Identidade

## Filosofia

TraduzAI é inspirado em **Lookupper** e **HUD futurista** (Cyberpunk 2077).

Visual deve ser:
- **Discreto** — não distrair do jogo
- **Moderno** — tema cyberpunk/neon
- **Rápido** — animações suaves, sem lag
- **Acessível** — contraste adequado

---

## Paleta de cores

| Elemento | Cor | Hex |
|---|---|---|
| Primário (Neon Ciano) | Ciano vibrante | `#00E5FF` |
| Secundário (Azul Elétrico) | Azul profundo | `#0F7FFF` |
| Terciário (Roxo Elétrico) | Roxo neon | `#A855F7` |
| Fundo escuro | Preto com tom azul | `#0B0F14` |
| Texto primário | Branco puro | `#FFFFFF` |
| Texto secundário | Cinza claro | `#CCCCCC` |
| Borda neon | Ciano claro | `#00E5FF` (1px) |

---

## Componentes

### Popup de tradução (MVP)

**Tamanho:** 300px de largura (ajustável por conteúdo), altura mínima 80px

**Localização:** Canto inferior direito da tela, com margem de 20px

**Estrutura:**
```
┌─────────────────────────────────────────┐
│ Missão Aceita                          │  ← Texto em português (bold, 16px)
│                                         │
│ Quest Accepted                          │  ← Texto original (cinza claro, 12px)
└─────────────────────────────────────────┘
   Borda 1px neon ciano | Fundo semi-transparente (#0B0F14 com 90% opacidade)
   Padding: 16px
```

**Animações:**
- **Fade-in:** 200ms ao aparecer (easing cubic)
- **Auto-dismiss:** 5s depois de exibir
- **Fade-out:** 200ms antes de desaparecer

**Comportamento:**
- Always-on-top (nunca atrás de outras janelas)
- Clique fecha imediatamente
- Não interfere com input do jogo
- Não captura mouse/teclado

### Ícone na bandeja

**Tamanho:** 16x16px (padrão Windows)

**Estilo:** Ícone futurista ou logo simplificado TraduzAI

**Menu de contexto:**
```
┌─────────────────┐
│ Abrir           │
│ ─────────────── │
│ Sair            │
└─────────────────┘
```

**Paleta do menu:** Fundo `#0B0F14`, texto `#FFFFFF`, hover ciano `#00E5FF`

### Region Selector (seleção de região)

**Overlay:** Fullscreen, semi-transparente, bloqueador de input

**Retângulo de seleção:**
- Borda: 2px neon ciano `#00E5FF`
- Interior: transparente com overlay escuro 60%
- Feedback visual enquanto arrasta

**Instruções (opcional):**
- Texto pequeno em canto superior esquerdo
- "Arraste para selecionar | ESC para cancelar"
- Cor: ciano claro `#00E5FF`

---

## QSS (Qt StyleSheet)

Arquivo: `traduzai/assets/style.qss`

```qss
/* Popup */
QDialog {
    background-color: rgba(11, 15, 20, 230);
    border: 1px solid #00E5FF;
    border-radius: 4px;
}

QLabel {
    color: #FFFFFF;
    font-family: Arial, sans-serif;
}

QLabel#translation {
    font-size: 16px;
    font-weight: bold;
    color: #00E5FF;
}

QLabel#original {
    font-size: 12px;
    color: #CCCCCC;
}

/* Tray Menu */
QMenu {
    background-color: #0B0F14;
    color: #FFFFFF;
    border: 1px solid #00E5FF;
}

QMenu::item:selected {
    background-color: #00E5FF;
    color: #0B0F14;
}

QMenu::separator {
    background-color: #0F7FFF;
    height: 1px;
}
```

---

## Referências visuais

- **Cyberpunk 2077 HUD** — neon, futurismo, interface minimalista
- **Wuthering Waves UI** — elegância moderna, cores pastel + neon
- **Lookupper** — popup discreto, não invasivo, rápido

---

## Acessibilidade

- Contraste mínimo: WCAG AA (4.5:1 para texto)
- Tamanho fonte mínimo: 12px
- Não usar cor como única forma de comunicação
- Texto em português e claro

---

## Performance Visual

- Animações: 60fps (não travar jogo)
- Transição fade: CPU-friendly (não usar efeitos pesados)
- Popup: renderizar fora da tela inicial, trazer para frente só quando necessário
- Cleanup: remover texturas e widgets após auto-dismiss

