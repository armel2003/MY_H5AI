# app/modules/filesystem.py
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
