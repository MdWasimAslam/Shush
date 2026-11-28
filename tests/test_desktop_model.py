"""First-run model cache verification and retry behavior."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch

from voxlock import desktop_model


def test_retry_keeps_verified_files_and_reuses_complete_cache():
    files = {"enroll.onnx": b"enrollment model", "chunk_int8.onnx": b"isolation model"}
    manifest = {name: (len(data), sha256(data).hexdigest()) for name, data in files.items()}

    with TemporaryDirectory() as directory, patch.object(desktop_model, "FILES", manifest):
        folder = Path(directory)
        with patch.object(desktop_model, "urlopen", side_effect=[BytesIO(files["enroll.onnx"]), BytesIO(b"bad")]):
            try:
                desktop_model.download_model(folder, stop=Event(), progress=lambda value: None)
            except ValueError as error:
                assert "integrity check" in str(error)
            else:
                raise AssertionError("Truncated download was accepted")
        cache = desktop_model.cache_path(folder)
        assert list(cache.iterdir()) == [cache / "enroll.onnx"]
        assert desktop_model.cached_model(folder) is None

        with patch.object(desktop_model, "urlopen", return_value=BytesIO(files["chunk_int8.onnx"])) as open_url:
            progress = []
            desktop_model.download_model(folder, stop=Event(), progress=progress.append)
            assert open_url.call_count == 1
            assert progress[-1] == 100
        assert desktop_model.cached_model(folder) == cache
        with patch.object(desktop_model, "urlopen", side_effect=AssertionError("unexpected network call")):
            desktop_model.download_model(folder, stop=Event(), progress=lambda value: None)


def test_repair_replaces_a_corrupt_file_of_the_expected_size():
    good = b"original model"
    manifest = {"enroll.onnx": (len(good), sha256(good).hexdigest())}
    with TemporaryDirectory() as directory, patch.object(desktop_model, "FILES", manifest):
        folder = Path(directory)
        cache = desktop_model.cache_path(folder)
        cache.mkdir(parents=True)
        dest = cache / "enroll.onnx"
        dest.write_bytes(bytes(len(good)))
        try:
            desktop_model.verify_model(cache, precision="int8", stop=Event())
        except ValueError as error:
            assert "failed verification" in str(error)
        else:
            raise AssertionError("Same-size corruption was accepted")
        with patch.object(desktop_model, "urlopen", return_value=BytesIO(good)) as open_url:
            desktop_model.download_model(folder, stop=Event(), progress=lambda value: None)
            assert open_url.call_count == 1
        assert dest.read_bytes() == good


if __name__ == "__main__":
    test_retry_keeps_verified_files_and_reuses_complete_cache()
    test_repair_replaces_a_corrupt_file_of_the_expected_size()
