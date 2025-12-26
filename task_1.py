import argparse
import os
import shutil
from pathlib import Path


def is_inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def unique_path(dst: Path) -> Path:
    # якщо файл з таким іменем вже існує — додаємо суфікс _1, _2, ...
    if not dst.exists():
        return dst
    stem, suf = dst.stem, dst.suffix
    i = 1
    while True:
        cand = dst.with_name(f"{stem}_{i}{suf}")
        if not cand.exists():
            return cand
        i += 1


def copy_one_file(src_file: Path, dst_root: Path) -> bool:
    ext = src_file.suffix.lower().lstrip(".") or "no_extension"
    dst_dir = dst_root / ext
    dst_dir.mkdir(parents=True, exist_ok=True)

    dst_file = unique_path(dst_dir / src_file.name)

    try:
        shutil.copy2(src_file, dst_file)  # копіюємо з метаданими
        return True
    except (OSError, PermissionError) as e:
        print(f"[!] Не вдалося скопіювати: {src_file} ({e})")
        return False


def scan_dir(src_dir: Path, dst_root: Path, skip_dir: Path | None, stats: dict) -> None:
    try:
        with os.scandir(src_dir) as it:
            for entry in it:
                p = Path(entry.path)
                try:
                    if entry.is_dir(follow_symlinks=False):
                        if skip_dir is not None and p.resolve() == skip_dir:
                            continue
                        scan_dir(p, dst_root, skip_dir, stats)
                    elif entry.is_file(follow_symlinks=False):
                        stats["files"] += 1
                        if copy_one_file(p, dst_root):
                            stats["copied"] += 1
                        else:
                            stats["errors"] += 1
                except (OSError, PermissionError) as e:
                    print(f"[!] Пропущено: {p} ({e})")
                    stats["errors"] += 1
    except (OSError, PermissionError) as e:
        print(f"[!] Немає доступу до директорії: {src_dir} ({e})")
        stats["errors"] += 1


def parse_args():
    parser = argparse.ArgumentParser(
        description="Рекурсивно копіює файли з директорії та сортує їх у піддиректорії за розширенням."
    )
    parser.add_argument("source", help="Шлях до вихідної директорії")
    parser.add_argument("dest", nargs="?", default="dist", help="Директорія призначення (за замовчуванням: dist)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    src = Path(args.source).expanduser()
    dst = Path(args.dest).expanduser()

    if not src.exists() or not src.is_dir():
        print("[!] Помилка: вихідна директорія не існує або це не директорія.")
        return

    # директорія призначення не може бути тією ж самою, що й вихідна
    if src.resolve() == dst.resolve():
        print("[!] Помилка: директорія призначення не може збігатися з вихідною.")
        return

    dst.mkdir(parents=True, exist_ok=True)

    # якщо dist всередині source — не заходимо туди під час обходу, щоб не копіювати нескінченно
    skip_dir = dst.resolve() if is_inside(dst, src) else None

    stats = {"files": 0, "copied": 0, "errors": 0}
    scan_dir(src, dst, skip_dir, stats)

    print(f"[i] Знайдено файлів: {stats['files']}")
    print(f"[i] Скопійовано: {stats['copied']}")
    print(f"[i] Помилок: {stats['errors']}")


if __name__ == "__main__":
    main()