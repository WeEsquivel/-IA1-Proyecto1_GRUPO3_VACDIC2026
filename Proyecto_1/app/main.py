from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

BASE = Path(__file__).resolve().parent

app = FastAPI(title="Logic Detective: Diagnóstico y Farmacia")
plantillas = Jinja2Templates(directory=BASE / "templates")


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(request, "inicio.html")
