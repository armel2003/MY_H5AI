from pathlib import Path



def format_size(size_bytes: int) -> str:
    """Formate la taille en Ko, Mo, etc."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes / 1024**2:.1f} MB"
    else:
        return f"{size_bytes / 1024**3:.1f} GB"


def read_one_folder(path: str) -> list[dict]:
    folder = Path(path)
    if not folder.exists() or not folder.is_dir():
        return []

    contents = []
    for entry in folder.iterdir():
        size = entry.stat().st_size if entry.is_file() else 0
        contents.append({
            "name": entry.name,
            "is_dir": entry.is_dir(),
            "size": format_size(size)
        })
    return contents


def read_folder_recursive(path: str, root: str = "", level: int = 0) -> list[dict]:
    result = []
    stack = [(Path(path), root, level)]

    while stack:
        current_dir, relative_path, current_level = stack.pop()
        try:
            for entry in sorted(current_dir.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                item_path = relative_path + "/" + entry.name if relative_path else entry.name
                size = entry.stat().st_size if entry.is_file() else 0
                info = {
                    "name": entry.name,
                    "is_dir": entry.is_dir(),
                    "path": item_path,
                    "level": current_level,
                    "size": format_size(size)
                }
                result.append(info)

                if entry.is_dir():
                    stack.append((entry, item_path, current_level + 1))
        except PermissionError:
            continue

    return result



