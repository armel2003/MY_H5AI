import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def build_tree(path: str) -> list:
    """
    Fonction récursive qui retourne la structure en arbre à partir du chemin donné.
    Chaque dossier peut contenir une liste d'enfants.
    """
    items = []
    try:
        for entry in sorted(os.listdir(path)):
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                items.append({
                    "name": entry,
                    "type": "directory",
                    "children": build_tree(full_path)
                })
            else:
                items.append({
                    "name": entry,
                    "type": "file"
                })
    except PermissionError:
        pass  # Ignore folders without permission
    return items

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    root_path = os.getcwd()  # Point de départ de l'arborescence
    tree = build_tree(root_path)
    return templates.TemplateResponse("index.html", {"request": request, "tree": tree})
