# Shush

Real-time caller voice isolation for Windows (built on VoxLock). Keeps your voice clear and removes background voices and steady noise.

## Project installation (from source)

Requires Python 3.9 or newer. From the repo folder in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[desktop]"
```

## What to use when

- **Testing code changes right away (fastest, no build needed):**
  ```powershell
  .venv\Scripts\python.exe -m voxlock.desktop
  ```
- **Rebuilding just the portable `.exe` after editing code:**
  ```powershell
  .venv\Scripts\python.exe -m PyInstaller --noconfirm packaging/windows/Shush.spec
  ```
  Then run `.\dist\Shush\Shush.exe`.
- **Building both the portable `.exe` and the Windows installer:**
  ```powershell
  .\packaging\windows\build.ps1
  ```
  Outputs:
  - App: `dist\Shush\Shush.exe`
  - Installer: `dist\Shush-1.3.1-Windows-x64-Setup.exe`
- **Running the already-built portable app:**
  ```powershell
  .\dist\Shush\Shush.exe
  ```
- **Launching with preferences wiped (clean slate):**
  ```powershell
  Stop-Process -Name Shush -Force -ErrorAction SilentlyContinue
  Remove-Item "$env:LOCALAPPDATA\Shush\settings.ini" -ErrorAction SilentlyContinue
  .\dist\Shush\Shush.exe
  ```
  Deletes `settings.ini` from `%LOCALAPPDATA%\Shush`, so onboarding runs again and every setting returns to its default. Your voice reference (`voice_reference.wav`) is kept.

> **Tip:** Onboarding runs automatically on first launch. To open it again later, go to **Settings → Guided setup** (or **Settings → Reset preferences**).

## License

Apache-2.0

## Credits

- **VoxLock** by Arbaz Siddiqui ([GitHub](https://github.com/arbazsiddiqui/voxlock)) — core real-time voice isolation engine (Apache-2.0).
- **REAL-TSE / WeSep** ([GitHub](https://github.com/REAL-TSE/wesep-real-tse)) — `tfmap_context_causal_100` baseline model trained by Ke Zhang, used as the base for VoxLock weights (Apache-2.0; attribution only, see [NOTICE](NOTICE)).
- **VB-CABLE** ([vb-audio.com/Cable](https://vb-audio.com/Cable/)) by VB-Audio Software — virtual audio cable for routing cleaned audio to calling apps.
- **Open-source libraries & assets**: [ONNX Runtime](https://github.com/microsoft/onnxruntime), [PySide6](https://doc.qt.io/qtforpython-6/), `sounddevice`, `soundfile`, `soxr`, `numpy`, `huggingface_hub`, and the **Inter** typeface.
