from fastapi import FastAPI, Query, HTTPException


app = FastAPI()

@app.get("/read-folder/")
def read_folder(path: str = Query(..., description="Chemin absolu vers le dossier")):
    try:
        files, folders = readFolder(path)
        return {
            "path": path,
            "files": files, 
            "folders": folders
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Erreur interne : " + str(e))
