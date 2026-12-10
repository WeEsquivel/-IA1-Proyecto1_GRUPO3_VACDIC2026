from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.administracion import router as administracion
from app.administracion_casos import router as administracion_casos
from app.analisis import router as analisis
from app.api import router
from app.bitacora import RegistroDeAcciones, router as bitacora
from app.consulta import router as consulta
from app.motor import Motor

BASE = Path(__file__).resolve().parent


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    motor = Motor()
    motor.cargar()
    app.state.motor = motor
    yield


app = FastAPI(title="Logic Detective: Diagnóstico y Farmacia", lifespan=ciclo_de_vida)
app.include_router(router)
app.include_router(consulta)
app.include_router(bitacora)
app.include_router(analisis)
app.include_router(administracion)
app.include_router(administracion_casos)
app.add_middleware(RegistroDeAcciones)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
plantillas = Jinja2Templates(directory=BASE / "templates")


@app.get("/salud")
def salud():
    return {"estado": "ok"}


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(request, "inicio.html", {"seccion": "inicio"})
