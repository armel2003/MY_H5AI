from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
from app.folder_reader import readFolder

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def build_tree(path: str) -> list:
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
        pass  
    return items

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    root_path = os.getcwd()  
    tree = build_tree(root_path)
    return templates.TemplateResponse("index.html", {"request": request, "tree": tree})

@app.get("/folder_reader", response_class=HTMLResponse)
async def list_folder(request: Request, path: str = Query(..., description="Chemin du dossier à lister")):
    try:
        files, folders = readFolder(path)
        return templates.TemplateResponse(
            "folder_reader.html",  
            {
                "request": request,
                "files": files,
                "folders": folders,
                "path": path
            }
        )
    except FileNotFoundError as e:
        return templates.TemplateResponse(
            "folder_reader.html",
            {
                "request": request,
                "error": str(e),
                "files": [],
                "folders": [],
                "path": path
            },
            status_code=404
        )
    except PermissionError as e:
        return templates.TemplateResponse(
            "folder_reader.html",
            {
                "request": request,
                "error": str(e),
                "files": [],
                "folders": [],
                "path": path
            },
            status_code=403
        )
