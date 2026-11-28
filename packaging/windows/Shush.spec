from importlib.metadata import distribution
from pathlib import Path
import sys


release = Path(SPECPATH)
root = release.parent.parent
datas = [
    (str(root / "LICENSE"), "licenses/Shush"),
    (str(root / "NOTICE"), "licenses/Shush"),
    (str(release / "THIRD-PARTY.md"), "licenses"),
    (str(root / "voxlock" / "assets" / "fonts"), "voxlock/assets/fonts"),
]

python_license = Path(sys.base_prefix) / "LICENSE.txt"
if python_license.is_file():
    datas.append((str(python_license), "licenses/Python"))

for name in ("numpy", "onnxruntime", "flatbuffers", "protobuf", "packaging", "soxr", "soundfile",
             "sounddevice", "PySide6-Essentials", "shiboken6", "cffi", "pycparser", "pyinstaller"):
    package = distribution(name)
    for file in package.files or ():
        if file.name.lower().startswith(("license", "licence", "copying", "thirdpartynotices")):
            datas.append((str(package.locate_file(file)), f"licenses/{name}/{file.parent.as_posix()}"))

for file in (release / "licenses").glob("*.txt"):
    datas.append((str(file), "licenses"))

analysis = Analysis(
    [str(release / "launch.py")],
    pathex=[str(root)],
    datas=datas,
    excludes=["huggingface_hub"],
)
# Trim non-Windows PortAudio binaries and unused Qt translation packs to reduce bundle size.
_drop_binaries = ("libportaudio.dylib", "libportaudioarm64", "libportaudio32bit")
analysis.binaries = [
    entry for entry in analysis.binaries
    if not any(tag in entry[0].lower() for tag in _drop_binaries)
]
analysis.datas = [
    entry for entry in analysis.datas
    if "pyside6/translations/" not in entry[0].replace("\\", "/").lower()
]
python_code = PYZ(analysis.pure)
executable = EXE(
    python_code,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="Shush",
    icon=str(release / "Shush.ico"),
    console=False,
    upx=False,
)
bundle = COLLECT(executable, analysis.binaries, analysis.datas, upx=False, name="Shush")
