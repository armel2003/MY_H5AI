from fastapi import FastAPI, Request, Query
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import datetime
import urllib.parse

from app.modules.filesystem import read_one_folder, read_folder_recursive

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

BASE_PATH = Path(".").resolve()

def sanitize_path(p: str) -> Path:
    final = (BASE_PATH / p).resolve()
    if not str(final).startswith(str(BASE_PATH)):
        return BASE_PATH
    return final

@app.get("/search")
def search_file(request: Request, query: str = Query(default=None)):
    tree = read_folder_recursive(".")
    all_files = read_folder_recursive(".")
    results = [f for f in all_files if query and query.lower() in f["name"].lower() and not f["is_dir"]]

    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": read_one_folder("."),
        "query": query,
        "results": results,
        "path": "",
        "tree": tree,
        "sort": "name"
    })

@app.get("/preview/{file_path:path}")
def preview_txt_file(request: Request, file_path: str):
    safe_path = sanitize_path(file_path)
    parent_path = safe_path.parent.relative_to(BASE_PATH) if safe_path.parent != BASE_PATH else ""
    tree = read_folder_recursive(".")

    if not safe_path.exists() or not safe_path.is_file() or safe_path.suffix != ".txt":
        return templates.TemplateResponse("index.html", {
            "request": request,
            "files": read_one_folder(safe_path.parent),
            "path": str(parent_path),
            "preview_content": "Fichier introuvable ou non autorisé.",
            "preview_name": file_path,
            "tree": tree,
            "sort": "name"
        })

    content = safe_path.read_text(encoding="utf-8", errors="ignore")
    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": read_one_folder(safe_path.parent),
        "path": str(parent_path),
        "preview_content": content,
        "preview_name": safe_path.name,
        "tree": tree,
        "sort": "name"
    })

@app.get("/{path:path}")
def browse(request: Request, path: str = "", sort: str = Query("name")):
    folder_path = sanitize_path(path)
    files = read_one_folder(folder_path)
    tree = read_folder_recursive(".")
    current_path = folder_path.relative_to(BASE_PATH)

    # Ajout du chemin absolu complet style `pwd`
    pwd_path = str(folder_path)

    # Ajout de l'entrée ".." si on n'est pas à la racine
    if current_path != Path(""):
        files.insert(0, {
            "name": "..",
            "is_dir": True,
            "size": "",
            "modified": "",
            "type": "dir",
            "ext": "",
        })

    def size_to_bytes(s):
        try:
            num, unit = s.split()
            num = float(num)
            return num * {"KB": 1024, "MB": 1024**2, "GB": 1024**3}.get(unit, 1)
        except:
            return 0

    if sort == "name":
        files.sort(key=lambda x: x["name"].lower())
    elif sort == "size":
        files.sort(key=lambda x: size_to_bytes(x.get("size", "0")), reverse=True)
    elif sort == "date":
        files.sort(
            key=lambda x: datetime.strptime(x.get("modified", "1970-01-01 00:00:00"), "%Y-%m-%d %H:%M:%S"),
            reverse=True
        )

    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": files,
        "path": str(current_path),
        "sort": sort,
        "tree": tree,
        "pwd_path": pwd_path
    })
