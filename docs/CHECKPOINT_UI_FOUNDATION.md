# CHECKPOINT_UI_FOUNDATION

Date: 2026-07-08

## Delivered

- Added a real `QMainWindow` entry point for TraduzAI.
- Added modular PyQt6 UI widgets:
  - `TraduzAIMainWindow`
  - `HomePage`
  - `NavigationPanel`
  - `CentralPanel`
  - `StatusPanel`
  - `RebeccaPanel`
  - `LucyPanel`
  - `OverlayWindow`
  - `TranslationOverlay`
  - `OCROverlay`
  - `StatusOverlay`
- Connected the new navigation buttons to the existing tray actions.
- Added optional asset discovery for the extracted UI reference pack.
- Added a moon center panel, character panels, scanline layer, fade-in, and status pulse.
- Added a tray menu action to reopen the main interface.
- Added tests proving that the new UI calls the existing tray/backend actions.

## Preserved

- OCR engine unchanged.
- Translator engine unchanged.
- Capture engine unchanged.
- OCR history system unchanged.
- OCR -> translation pipeline unchanged.

## Validation

Run:

```powershell
$env:PYTHONPATH=(Get-Location).Path; pytest
```

Expected:

```text
All tests pass.
```

## Next Gate

CHECKPOINT_LAYOUT_MASTER:

- Refine responsive layout.
- Improve image cropping/composition.
- Decide whether character assets need transparent cutouts.
- Add theme files only after the structure is approved.
