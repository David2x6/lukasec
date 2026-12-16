"""Install the project's verified LoRA and Qwen weights into a private local directory."""
import argparse
from hashlib import sha256, file_digest
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
from zipfile import ZipFile, BadZipFile

ROOT = Path(__file__).resolve().parents[1] / "models"
REVISION = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
BASE_URL = f"https://huggingface.co/Qwen/Qwen3-1.7B/resolve/{REVISION}/"
ADAPTER_URL = "https://github.com/tuicodengu/lukasec/releases/download/v2.0.0/LukaSec-LoRA.zip"
CHECKSUMS = {key: digest for digest, key in
             (line.split("  ", 1) for line in Path(__file__).with_name("models.sha256").read_text().splitlines())}


def matches(target, digest):
    if not target.is_file():
        return False
    with target.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest() == digest


def store(stream, key):
    """Verify each new file before publishing it. Never replace a different local checkpoint."""
    dest = ROOT / key
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if matches(dest, CHECKSUMS[key]):
            return
        raise ValueError(f"Tệp có sẵn khác bản chuẩn. Hãy chuyển tệp ra ngoài rồi chạy lại: {dest}")
    digest = sha256()
    with NamedTemporaryFile(dir=dest.parent, delete=False, suffix=".part") as handle:
        temporary = Path(handle.name)
        try:
            while block := stream.read(4 * 1024 * 1024):
                digest.update(block)
                handle.write(block)
            handle.close()
            if digest.hexdigest() != CHECKSUMS[key]:
                raise ValueError(f"Sai SHA-256 của {key}. Hãy tải lại.")
            temporary.rename(dest)
        finally:
            temporary.unlink(missing_ok=True)


def install_adapter(archive):
    # Read only the two known members. Do not extract arbitrary ZIP paths.
    with ZipFile(archive) as bundle:
        keys = {k for k in CHECKSUMS if k.startswith("adapter/")}
        if set(bundle.namelist()) != keys or len(bundle.infolist()) != len(keys):
            raise ValueError("Gói LoRA không đúng định dạng của LukaSec.")
        for key in sorted(keys):
            if bundle.getinfo(key).file_size > 10 * 1024 * 1024:
                raise ValueError("Kích thước tệp LoRA không hợp lệ.")
            with bundle.open(key) as stream:
                store(stream, key)


def prepare(archive):
    ROOT.mkdir(parents=True, exist_ok=True)
    if archive:
        install_adapter(archive)
    elif not all(matches(ROOT / key, digest) for key, digest in CHECKSUMS.items() if key.startswith("adapter/")):
        print("Đang tải LoRA của LukaSec…", flush=True)
        with NamedTemporaryFile(dir=ROOT, suffix=".zip") as tmp:
            with urlopen(ADAPTER_URL, timeout=90) as response:
                shutil.copyfileobj(response, tmp)
            tmp.flush()
            install_adapter(tmp.name)
    for key, digest in CHECKSUMS.items():
        if not key.startswith("Qwen3-1.7B/"):
            continue
        target = ROOT / key
        if target.exists():
            if not matches(target, digest):
                raise ValueError(f"Tệp có sẵn khác bản chuẩn. Hãy chuyển tệp ra ngoài rồi chạy lại: {target}")
            continue
        print(f"Đang tải {key}…", flush=True)
        with urlopen(BASE_URL + target.name + "?download=true", timeout=120) as stream:
            store(stream, key)
    print("Đã kiểm tra SHA-256 của Qwen và LoRA.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", help="Gói LukaSec-LoRA.zip có sẵn trên máy")
    try:
        prepare(parser.parse_args().archive)
    except (OSError, BadZipFile, ValueError, EOFError) as exc:
        parser.exit(1, f"Không cài được mô hình. {exc}\n")
