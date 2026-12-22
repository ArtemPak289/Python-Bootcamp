from __future__ import annotations

import asyncio
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from exercise1.downloader import (  # noqa: E402
    build_filename,
    download_image,
    format_download_summary,
    run_downloader,
    validate_save_dir,
)


def test_validate_save_dir_and_filename(tmp_path: Path):
    target = tmp_path / "nested" / "images"
    resolved = validate_save_dir(str(target))
    assert resolved == target.resolve()
    assert target.is_dir()

    # File path instead of directory must fail
    regular_file = tmp_path / "not_a_dir.txt"
    regular_file.write_text("hi", encoding="utf-8")
    assert validate_save_dir(str(regular_file)) is None
    assert validate_save_dir("   ") is None

    assert build_filename("https://example.com/a/swamp_15.jpg?w=100", 1) == "1_swamp_15.jpg"
    assert build_filename("https://example.com/", 2, "image/png").startswith("2_image_2")


def test_download_image_success_and_error(tmp_path: Path):
    async def fake_fetcher(url: str) -> tuple[bytes, str | None]:
        if "bad" in url:
            raise RuntimeError("DNS failure")
        return b"\x89PNG\r\n\x1a\nFAKE", "image/png"

    ok = asyncio.run(
        download_image(
            "https://example.com/parrot.png",
            tmp_path,
            1,
            fetcher=fake_fetcher,
        )
    )
    assert ok.status == "Success"
    assert ok.filepath is not None
    assert ok.filepath.read_bytes().startswith(b"\x89PNG")

    err = asyncio.run(
        download_image(
            "https://bad.invalid/img.png",
            tmp_path,
            2,
            fetcher=fake_fetcher,
        )
    )
    assert err.status == "Error"
    assert err.filepath is None
    assert "DNS failure" in (err.error or "")


def test_interactive_downloader_concurrent_and_reprompts_bad_dir(tmp_path: Path):
    blocking_file = tmp_path / "file_not_dir"
    blocking_file.write_text("x", encoding="utf-8")
    good_dir = tmp_path / "downloads"

    inputs = iter(
        [
            str(blocking_file),  # Invalid: file instead of dir -> reprompt
            str(good_dir),
            "https://example.com/img1.jpg",
            "https://bad-link.invalid/img2.png",
            "https://example.com/img3.jpg",
            "",  # End input
        ]
    )
    printed: list[str] = []

    async def slow_fetcher(url: str) -> tuple[bytes, str | None]:
        await asyncio.sleep(0.03)
        if "bad-link" in url:
            raise OSError("Unreachable host")
        return f"data:{url}".encode("utf-8"), "image/jpeg"

    results, summary = asyncio.run(
        run_downloader(
            input_fn=lambda _prompt: next(inputs),
            print_fn=printed.append,
            fetcher=slow_fetcher,
        )
    )

    assert len(results) == 3
    assert [r.status for r in results] == ["Success", "Error", "Success"]
    assert any("Invalid path" in line for line in printed)
    assert any("Waiting for remaining downloads" in line for line in printed)
    assert "https://example.com/img1.jpg" in summary
    assert "Success" in summary and "Error" in summary
    assert len(list(good_dir.iterdir())) == 2
    assert format_download_summary(results) == summary
