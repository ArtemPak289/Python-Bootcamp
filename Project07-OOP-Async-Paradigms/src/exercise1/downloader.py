"""Task 2: Asynchronous concurrent image downloader with summary table."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
import mimetypes
from pathlib import Path
from urllib.parse import urlparse

import aiohttp

from exercise0.logic import format_ascii_table

Fetcher = Callable[[str], Awaitable[tuple[bytes, str | None]]]


@dataclass
class DownloadResult:
    url: str
    status: str  # "Success" or "Error"
    filepath: Path | None = None
    error: str | None = None


def validate_save_dir(raw_path: str) -> Path | None:
    """Validate (and create if needed) a writable target directory."""
    cleaned = raw_path.strip()
    if not cleaned:
        return None
    target = Path(cleaned).expanduser()
    try:
        target.mkdir(parents=True, exist_ok=True)
        if not target.is_dir():
            return None
        probe = target / ".write_probe.tmp"
        probe.write_bytes(b"ok")
        probe.unlink()
        return target.resolve()
    except OSError:
        return None


def prompt_save_dir(
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
) -> Path:
    """Repeatedly prompt the user until a valid writable directory path is given."""
    while True:
        raw = input_fn("Enter directory path to save images: ")
        valid = validate_save_dir(raw)
        if valid is not None:
            return valid
        print_fn("Invalid path or no write permission. Please enter another directory.")


def build_filename(url: str, index: int, content_type: str | None = None) -> str:
    """Extract a safe filename from a URL, falling back to an indexed name."""
    parsed = urlparse(url)
    candidate = Path(parsed.path).name
    safe = "".join(ch for ch in candidate if ch.isalnum() or ch in ("-", "_", "."))
    if not safe or safe in (".", ".."):
        ext = ""
        if content_type:
            mime = content_type.split(";")[0].strip()
            ext = mimetypes.guess_extension(mime) or ""
        safe = f"image_{index}{ext or '.bin'}"
    return f"{index}_{safe}"


async def _aiohttp_fetch(session: aiohttp.ClientSession, url: str) -> tuple[bytes, str | None]:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Invalid HTTP/HTTPS URL")
    async with session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}")
        payload = await response.read()
        if not payload:
            raise RuntimeError("Empty response body")
        return payload, response.headers.get("Content-Type")


async def download_image(
    url: str,
    save_dir: Path,
    index: int,
    *,
    session: aiohttp.ClientSession | None = None,
    fetcher: Fetcher | None = None,
) -> DownloadResult:
    """Download a single image asynchronously without raising on failures."""
    try:
        if fetcher is not None:
            data, content_type = await fetcher(url)
        elif session is not None:
            data, content_type = await _aiohttp_fetch(session, url)
        else:
            async with aiohttp.ClientSession() as temp_session:
                data, content_type = await _aiohttp_fetch(temp_session, url)

        filename = build_filename(url, index, content_type)
        dest = save_dir / filename
        await asyncio.to_thread(dest.write_bytes, data)
        return DownloadResult(url=url, status="Success", filepath=dest)
    except Exception as exc:  # noqa: BLE001 — Task requires never terminating on download errors
        return DownloadResult(url=url, status="Error", error=str(exc))


def format_download_summary(results: list[DownloadResult]) -> str:
    """Format the summary table of download results."""
    return format_ascii_table(
        ("Link", "Status"),
        [(r.url, r.status) for r in results],
    )


async def run_downloader(
    *,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
    fetcher: Fetcher | None = None,
) -> tuple[list[DownloadResult], str]:
    """Interactively read image URLs and download them concurrently in the background."""
    save_dir = prompt_save_dir(input_fn=input_fn, print_fn=print_fn)
    tasks: list[asyncio.Task[DownloadResult]] = []
    index = 0

    async def _run_loop(session: aiohttp.ClientSession | None) -> list[DownloadResult]:
        nonlocal index
        while True:
            try:
                raw_url = await asyncio.to_thread(input_fn, "Enter image URL (empty line to finish): ")
            except EOFError:
                break
            url = raw_url.strip()
            if not url:
                break
            index += 1
            tasks.append(
                asyncio.create_task(
                    download_image(url, save_dir, index, session=session, fetcher=fetcher)
                )
            )

        if any(not t.done() for t in tasks):
            print_fn("Waiting for remaining downloads to finish...")
        if not tasks:
            return []
        return list(await asyncio.gather(*tasks))

    if fetcher is not None:
        results = await _run_loop(None)
    else:
        async with aiohttp.ClientSession() as session:
            results = await _run_loop(session)

    summary = format_download_summary(results)
    print_fn(summary)
    return results, summary


def main() -> None:
    asyncio.run(run_downloader())


if __name__ == "__main__":
    main()
