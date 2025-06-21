from fastapi import FastAPI, Request, Query
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import datetime

from app.modules.filesystem import read_one_folder, read_folder_recursive

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

BASE_PATH = Path(".")

@app.get("/search")
def search_file(request: Request, query: str = Query(default=None)):
    if not query:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "files": read_one_folder("."),
            "path": "",
            "query": "",
            "results": []
        })

    all_files = read_folder_recursive(".")
    results = [f for f in all_files if query.lower() in f["name"].lower() and not f["is_dir"]]
    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": read_one_folder("."),
        "query": query,
        "results": results,
        "path": ""
    })

@app.get("/preview/{file_path:path}")
def preview_txt_file(request: Request, file_path: str):
    full_path = BASE_PATH / file_path
    parent_path = str(full_path.parent.relative_to(BASE_PATH)) if full_path.parent != BASE_PATH else ""

    if not full_path.exists() or not full_path.is_file() or not full_path.suffix == ".txt":
        return templates.TemplateResponse("index.html", {
            "request": request,
            "files": read_one_folder(full_path.parent),
            "path": parent_path,
            "preview_content": "Fichier introuvable ou non autorisé.",
            "preview_name": file_path
        })

    content = full_path.read_text(encoding="utf-8", errors="ignore")
    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": read_one_folder(full_path.parent),
        "path": parent_path,
        "preview_content": content,
        "preview_name": full_path.name
    })

@app.get("/{path:path}")
def browse(request: Request, path: str = "", sort: str = Query("name")):
    folder_path = BASE_PATH / path
    files = read_one_folder(folder_path)

    if sort == "name":
        files.sort(key=lambda x: x["name"].lower())
    elif sort == "size":
        def size_to_float(s):
            try:
                return float(s.split()[0])
            except:
                return 0
        files.sort(key=lambda x: size_to_float(x.get("size", "0")), reverse=True)
    elif sort == "date":
        files.sort(
            key=lambda x: datetime.strptime(x.get("modified", "1970-01-01 00:00:00"), "%Y-%m-%d %H:%M:%S"),
            reverse=True
        )

    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": files,
        "path": path,
        "sort": sort
    })

@app.get("/tree/{path:path}")
def browse_tree(request: Request, path: str = ""):
    folder_path = BASE_PATH / path
    tree = read_folder_recursive(folder_path)
    return templates.TemplateResponse("tree.html", {
        "request": request,
        "tree": tree,
        "path": path
    })
