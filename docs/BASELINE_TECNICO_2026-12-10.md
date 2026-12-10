# Baseline técnico do TraduzAI — 10/12/2026

Este documento registra as melhorias incluídas nesta versão de referência e os resultados observados na validação local.

## Melhorias e correções

1. **Janela inicial mais rápida:** a janela principal é exibida antes da configuração da bandeja e do registro da tecla de atalho. A configuração dos serviços começa após a primeira pintura da interface.
2. **Inicialização pesada fora da interface:** RapidOCR, Transformers e o modelo de tradução são preparados no worker dedicado. A interface mostra `STARTING` até os serviços terminarem de inicializar; depois mostra `READY` ou `OFFLINE`.
3. **OCR e tradução sem bloquear a janela:** um worker `QObject` em `QThread` reutiliza os motores e processa cada captura fora da MainThread. Os resultados retornam por sinais para a interface.
4. **Concorrência controlada:** o pipeline rejeita uma segunda captura enquanto a anterior está em processamento, sem acumular tarefas.
5. **Hotkey encaminhada com segurança:** ALT+Q solicita a abertura do seletor por sinal Qt, mantendo a criação de widgets na thread principal.
6. **Captura após fechar o seletor:** o overlay fecha antes da captura, com um pequeno atraso para permitir que o Windows o remova da imagem capturada.
7. **Persistência e janelas existentes preservadas:** o objeto OCR original continua sendo salvo no histórico; diagnóstico, histórico e notificações são atualizados pela thread principal.
8. **Painéis Rebecca e Lucy corrigidos:** o texto de função passou a ser opcional em `CharacterPanel`, de modo que as chamadas atuais podem omitir essas legendas sem passar um caminho de imagem para `QLabel` como se fosse texto.
9. **Encerramento ordenado:** o app deixa de aceitar novas tarefas e aguarda o worker terminar antes de destruir a `QThread`.

## Medições de inicialização

- Antes da mudança, `import traduzai.main` levou aproximadamente **7,0 s** neste ambiente; o import do Transformers respondeu por cerca de **5,3 s**.
- Depois da mudança, o import do entry point levou aproximadamente **0,08 s** e a janela foi exibida em aproximadamente **0,17 s** num teste Qt offscreen.
- São medições locais; o tempo de pintura pode variar conforme máquina, cache e ambiente gráfico.

## Validação

- Testes focados de OCR, carregamento do tradutor e worker: **8 passaram**.
- Suíte completa (`QT_QPA_PLATFORM=offscreen`, diretório `tests/`): **21 passaram e 4 falharam**.
- Falha de interface: `test_main_window_navigation_calls_existing_tray_actions` procura o botão `SELECT REGION`, enquanto a interface atual usa outra ação de navegação.
- Três falhas de tradução: os testes esperam `Missão Aceita`, mas o modelo local instalado retorna `Aceitado Quested` para `Quest Accepted`.
- `py_compile` e `git diff --check` passaram.

As quatro falhas estão registradas para que esta baseline não seja confundida com uma suíte totalmente aprovada. O patch de inicialização não altera o algoritmo nem o modelo de tradução.

## Proteção de dados locais

Histórico OCR, logs, capturas, cache e arquivos `.code-workspace` são dados locais e permanecem fora do controle de versão, protegidos pelo `.gitignore`. Os relatórios locais em `project_history/audits/` também não fazem parte desta atualização.
