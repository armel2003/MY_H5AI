from pathlib import Path

def read_one_folder(path: str) -> list[dict]:
    
    folder = Path(path)
    if not folder.exists() or not folder.is_dir():
        return []

    contents = []
    for entry in folder.iterdir():
        contents.append({
            "name": entry.name,
            "is_dir": entry.is_dir(),
        })
    return contents


def read_folder_recursive(path: str, root: str = "") -> list[dict]:
   
    result = []
    stack = [(Path(path), root)]

    while stack:
        current_dir, relative_path = stack.pop()
        try:
            for entry in current_dir.iterdir():
                item_path = relative_path + "/" + entry.name if relative_path else entry.name
                info = {
                    "name": entry.name,
                    "is_dir": entry.is_dir(),
                    "path": item_path
                }
                result.append(info)

                if entry.is_dir():
                    stack.append((entry, item_path))
        except PermissionError:

            continue

    return result
