#!/usr/bin/env python3
"""
zip_books.py - Create individual .zip archives for every <book>_<lang>.json file.

By default, writes compressed archives to `dist/<book>/<book>_<lang>.zip` so the
Git working tree stays clean for release uploads. Use `--in-place` to write each
`.zip` next to its `.json` file instead.

Usage:
  python scripts/zip_books.py                     # Individual .zip per JSON file
  python scripts/zip_books.py --bundle            # One .zip bundle per book (e.g. dist/bhagavadgita.zip)
  python scripts/zip_books.py --books bhagavadgita bhagavatam
  python scripts/zip_books.py --in-place
"""

import argparse
import zipfile
from pathlib import Path
from typing import Iterable, List

REPO_ROOT = Path(__file__).resolve().parent.parent
BOOKS_ROOT = REPO_ROOT / "book"
BOOK_DIRS = ("bhagavadgita", "bhagavatam", "chaitanyam", "mahabharatam", "ramayanam")


def iter_json_files(books: Iterable[str]) -> List[Path]:
    """Return sorted list of JSON files across the selected book directories."""
    files: List[Path] = []
    for book in books:
        book_dir = BOOKS_ROOT / book
        if not book_dir.is_dir():
            print(f"[warn] Skipping missing directory: {book_dir}")
            continue
        files.extend(sorted(book_dir.glob("*.json")))
    return files


def zip_single_file(json_path: Path, out_zip: Path, overwrite: bool) -> tuple[int, int]:
    """Compress one JSON file into `out_zip` and return (raw_bytes, zip_bytes)."""
    raw_size = json_path.stat().st_size
    if out_zip.exists() and not overwrite:
        return raw_size, out_zip.stat().st_size

    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        out_zip,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as zf:
        zf.write(json_path, arcname=json_path.name)

    return raw_size, out_zip.stat().st_size


def zip_book_bundle(book: str, out_zip: Path, overwrite: bool) -> tuple[int, int, int]:
    """Compress all JSON files for `book` into one bundle `out_zip`."""
    json_files = iter_json_files([book])
    if not json_files:
        return 0, 0, 0

    raw_size = sum(p.stat().st_size for p in json_files)
    if out_zip.exists() and not overwrite:
        return len(json_files), raw_size, out_zip.stat().st_size

    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        out_zip,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as zf:
        for json_path in json_files:
            zf.write(json_path, arcname=f"{book}/{json_path.name}")

    return len(json_files), raw_size, out_zip.stat().st_size


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create .zip archives for Granthanidhi JSON files."
    )
    parser.add_argument(
        "--books",
        nargs="+",
        default=list(BOOK_DIRS),
        help="Book directories to process (default: all 5 books).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=REPO_ROOT / "dist",
        help="Output root directory when not using --in-place (default: ./dist).",
    )
    parser.add_argument(
        "--bundle",
        action="store_true",
        help="Create one .zip bundle per book (e.g. dist/bhagavadgita.zip) instead of per-file zips.",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Write each .zip file next to its source .json file (ignored with --bundle).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing .zip files instead of skipping them.",
    )
    args = parser.parse_args()

    if args.bundle:
        total_raw = 0
        total_zip = 0
        total_files = 0
        for book in args.books:
            out_zip = args.out_dir / f"{book}.zip"
            count, raw_bytes, zip_bytes = zip_book_bundle(book, out_zip, overwrite=args.overwrite)
            if count == 0:
                continue
            total_files += count
            total_raw += raw_bytes
            total_zip += zip_bytes
            ratio = (1.0 - (zip_bytes / raw_bytes)) * 100.0 if raw_bytes else 0.0
            print(
                f"{book} ({count} files) -> {out_zip.relative_to(REPO_ROOT)} "
                f"({raw_bytes / 1e6:.2f} MB -> {zip_bytes / 1e6:.2f} MB, -{ratio:.1f}%)"
            )
        total_ratio = (1.0 - (total_zip / total_raw)) * 100.0 if total_raw else 0.0
        print(
            f"\nDone: {len(args.books)} bundles ({total_files} files) | "
            f"{total_raw / 1e6:.2f} MB -> {total_zip / 1e6:.2f} MB (-{total_ratio:.1f}%)"
        )
        return

    json_files = iter_json_files(args.books)
    if not json_files:
        print("No JSON files found.")
        return

    total_raw = 0
    total_zip = 0
    for idx, json_path in enumerate(json_files, start=1):
        book_name = json_path.parent.name
        if args.in_place:
            out_zip = json_path.with_suffix(".zip")
        else:
            out_zip = args.out_dir / book_name / f"{json_path.stem}.zip"

        raw_bytes, zip_bytes = zip_single_file(json_path, out_zip, overwrite=args.overwrite)
        total_raw += raw_bytes
        total_zip += zip_bytes
        ratio = (1.0 - (zip_bytes / raw_bytes)) * 100.0 if raw_bytes else 0.0
        print(
            f"[{idx:02d}/{len(json_files)}] {book_name}/{json_path.name} -> "
            f"{out_zip.relative_to(REPO_ROOT)} "
            f"({raw_bytes / 1e6:.2f} MB -> {zip_bytes / 1e6:.2f} MB, -{ratio:.1f}%)"
        )

    total_ratio = (1.0 - (total_zip / total_raw)) * 100.0 if total_raw else 0.0
    print(
        f"\nDone: {len(json_files)} files | "
        f"{total_raw / 1e6:.2f} MB -> {total_zip / 1e6:.2f} MB (-{total_ratio:.1f}%)"
    )


if __name__ == "__main__":
    main()
