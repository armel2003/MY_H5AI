from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.modules.filesystem import read_one_folder, read_folder_recursive

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


BASE_PATH = Path(".")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/{path:path}")
def browse(request: Request, path: str = ""):
    folder_path = BASE_PATH / path
    files = read_one_folder(folder_path)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "files": files,
        "path": path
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