from pathlib import Path
from datetime import datetime
from elasticsearch import Elasticsearch

es = Elasticsearch("http://localhost:8000")

def search_by_name(index: str, name: str):
    query = {
        "query": {
            "match": {
                "name": name
            }
        }
    }
    response = es.search(index=index, body=query)
    return response["hits"]["hits"]

def get_file_type(entry: Path) -> str:
    if entry.is_dir():
        return "dir"
    elif entry.suffix in ['.png', '.jpg', '.jpeg', '.gif']:
        return "image"
    elif entry.suffix in ['.txt', '.md', '.log']:
        return "text"
    else:
        return "other"

def format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes / 1024**2:.1f} MB"
    else:
        return f"{size_bytes / 1024**3:.1f} GB"

def format_date(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

def read_one_folder(path: str) -> list[dict]:
    folder = Path(path)
    if not folder.exists() or not folder.is_dir():
        return []

    contents = []
    for entry in folder.iterdir():
        size = entry.stat().st_size if entry.is_file() else 0
        modified = format_date(entry.stat().st_mtime)
        contents.append({
            "name": entry.name,
            "is_dir": entry.is_dir(),
            "size": format_size(size),
            "modified": modified,
            "type": get_file_type(entry),
            "ext": entry.suffix.lstrip(".")
        })
    return contents

def read_folder_recursive(path: str, root: str = "", level: int = 0) -> list[dict]:
    result = []
    stack = [(Path(path), root, level)]

    while stack:
        current_dir, relative_path, current_level = stack.pop()
        try:
            for entry in sorted(current_dir.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
                item_path = str(Path(relative_path) / entry.name).replace("\\", "/")
                size = entry.stat().st_size if entry.is_file() else 0
                modified = format_date(entry.stat().st_mtime)
                info = {
                    "name": entry.name,
                    "is_dir": entry.is_dir(),
                    "path": item_path,
                    "level": current_level,
                    "size": format_size(size),
                    "modified": modified,
                    "type": get_file_type(entry),
                    "ext": entry.suffix.lstrip(".")
                }
                result.append(info)

                if entry.is_dir():
                    stack.append((entry, item_path, current_level + 1))
        except PermissionError:
            continue

    return result

def filter_tree_visible(tree: list[dict], current_path: str) -> list[dict]:
    visible = []
    for item in tree:
        if (
            current_path == item["path"]
            or current_path.startswith(item["path"] + "/")
            or item["path"].startswith(current_path + "/")
            or item["path"] == ""
        ):
            visible.append(item)
    return visible
