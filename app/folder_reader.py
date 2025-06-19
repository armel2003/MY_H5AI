import os
from typing import List, Tuple


def readFolder(path: str) -> Tuple[List[str], List[str]]:
    try:
        files = []
        folders = []
        with os.scandir(path) as entries:
            for entry in entries:
                if entry.is_file():
                    files.append(entry.name)
                elif entry.is_dir():
                    folders.append(entry.name)
        return files, folders
    except FileNotFoundError:
        raise FileNotFoundError(f"Le dossier '{path}' n'existe pas.")
    except PermissionError:
        raise PermissionError(f"Permission refusée pour accéder à '{path}'.")
