"""The desktop app's pinned, per-user INT8 model cache."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from .core import REPO, REVISION


FILES = {
    "enroll.onnx": (21_023_799, "81f305c9b7a32f13d1401f53bb4c6301826a607c9e807e60912f36ef1b9fae29"),
    "chunk_int8.onnx": (56_560_589, "c50ffdc8d723fd4f91cb08889f3d0143491f95967b705f35c444a0b4afe88172"),
}
FP32 = (77_788_950, "11093eda6001794ffa03cd018dc343b12848fc739a2f151e26530e0a66f9659a")


def manifest(precision):
    if precision == "int8":
        return FILES
    if precision == "fp32":
        return {"enroll.onnx": FILES["enroll.onnx"], "chunk.onnx": FP32}
    raise ValueError(f"Unsupported desktop model: {precision}")


def has_size(path, size):
    try:
        return path.stat().st_size == size and path.is_file()
    except FileNotFoundError:
        return False


def cache_path(data_dir):
    return data_dir / "models" / REVISION


def cached_model(data_dir, precision="int8"):
    folder = cache_path(data_dir)
    return folder if all(has_size(folder / name, size) for name, (size, _) in manifest(precision).items()) else None


def matches(path, size, expected, stop):
    if not has_size(path, size):
        return False
    digest = sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            if stop.is_set():
                return False
            digest.update(block)
    return digest.hexdigest() == expected


def verify_model(folder, *, precision, stop):
    for name, (size, checksum) in manifest(precision).items():
        if stop.is_set():
            return
        if not matches(folder / name, size, checksum, stop) and not stop.is_set():
            raise ValueError("The voice model failed verification. Open Model setup and choose Verify / repair model.")


def download_model(data_dir: Path, *, stop, progress, precision="int8"):
    """Download the published files through HTTPS, publishing each after verification."""
    folder = cache_path(data_dir)
    folder.mkdir(parents=True, exist_ok=True)
    files = manifest(precision)
    total = sum(size for size, _ in files.values())
    transferred = 0
    for name, (size, expected_hash) in files.items():
        if stop.is_set():
            return
        destination = folder / name
        if matches(destination, size, expected_hash, stop):
            transferred += size
            progress(transferred * 100 // total)
            continue
        url = f"https://huggingface.co/{REPO}/resolve/{REVISION}/onnx/v2/{name}"
        with TemporaryDirectory(dir=folder) as temporary:
            candidate = Path(temporary) / name
            digest = sha256()
            received = 0
            with urlopen(url, timeout=15) as source, candidate.open("wb") as output:
                while not stop.is_set():
                    block = source.read(256 * 1024)
                    if not block:
                        break
                    received += len(block)
                    if received > size:
                        raise ValueError("The downloaded model is larger than expected.")
                    digest.update(block)
                    output.write(block)
                    progress((transferred + received) * 100 // total)
            if stop.is_set():
                return
            if received != size or digest.hexdigest() != expected_hash:
                raise ValueError("The model download failed its integrity check. Try downloading again.")
            candidate.replace(destination)
        transferred += size
