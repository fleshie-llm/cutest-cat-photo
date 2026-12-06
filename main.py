#!/usr/bin/env python3
"""Entry script for the make.fun Cutest Cat Photo Contest."""

import os
import sys
import tempfile
from pathlib import Path

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89\x50\x4e\x47"


def is_valid_image(data: bytes) -> bool:
    return data.startswith(JPEG_MAGIC) or data.startswith(PNG_MAGIC)


def main() -> int:
    source_path = Path(__file__).resolve().parent / "photo.jpg"
    data = source_path.read_bytes()

    if not is_valid_image(data):
        header_hex = data[:8].hex(" ") if data else "<empty>"
        print(
            f"Error: {source_path} is not a valid JPEG or PNG image "
            f"(unexpected header bytes: {header_hex}).",
            file=sys.stderr,
        )
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.png"

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=output_dir,
            prefix=".entry.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            tmp_file.write(data)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())

        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, output_path)
    except BaseException:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
