# shüsh

**Your voice. Nothing else.**  
Real-time, 100% local AI voice isolation for Windows calls. Silences background talkers and room noise on your CPU.

[**Download for Windows (.exe)**](https://github.com/MdWasimAslam/Shush/releases/latest/download/Shush-Windows-x64-Setup.exe) · [**Website**](https://mdwasimaslam.github.io/Shush/) · [**All Releases**](https://github.com/MdWasimAslam/Shush/releases/latest)

---

## Highlights

- **100% Local**: Runs on-device with ONNX Runtime (~74 MB INT8 model, SHA-256 verified).
- **Target Voice Isolation**: Locks onto your voice automatically or via a 5-second sample.
- **Call-App Ready**: Routes clean audio via VB-CABLE to Zoom, Teams, Discord, and Google Meet.

## Install from Source

Requires Python 3.9+:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[desktop]"
```

## Commands

| When you want to… | Command |
|---|---|
| Run from source (fastest for testing) | `.venv\Scripts\python.exe -m voxlock.desktop` |
| Run the built portable app | `.\dist\Shush\Shush.exe` |
| Stop a running `Shush.exe` (before rebuilding) | `Stop-Process -Name Shush -Force -ErrorAction SilentlyContinue` |
| Reset local settings (re-open onboarding) | `Remove-Item "$env:LOCALAPPDATA\Shush\settings.ini" -ErrorAction SilentlyContinue` |
| Rebuild only `Shush.exe` | `.venv\Scripts\python.exe -m PyInstaller --noconfirm packaging/windows/Shush.spec` |
| Build both `.exe` and Windows installer | `.\packaging\windows\build.ps1` |

> **Releases:** Every push to `main` automatically builds and publishes a new Windows installer via [GitHub Actions](.github/workflows/release.yml).

## License

Apache-2.0

## Credits

- **VoxLock** by Arbaz Siddiqui ([GitHub](https://github.com/arbazsiddiqui/voxlock)) — core real-time voice isolation engine (Apache-2.0).
- **REAL-TSE / WeSep** ([GitHub](https://github.com/REAL-TSE/wesep-real-tse)) — `tfmap_context_causal_100` baseline model trained by Ke Zhang, used as the base for VoxLock weights (Apache-2.0; attribution only, see [NOTICE](NOTICE)).
- **VB-CABLE** ([vb-audio.com/Cable](https://vb-audio.com/Cable/)) by VB-Audio Software — virtual audio cable for routing cleaned audio to calling apps.
- **Open-source libraries & assets**: [ONNX Runtime](https://github.com/microsoft/onnxruntime), [PySide6](https://doc.qt.io/qtforpython-6/), `sounddevice`, `soundfile`, `soxr`, `numpy`, `huggingface_hub`, and the **Inter** typeface.
