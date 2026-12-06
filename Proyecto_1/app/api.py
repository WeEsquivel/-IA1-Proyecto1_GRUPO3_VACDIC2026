from fastapi import APIRouter, Depends, HTTPException, Path, Request

from app.motor import ErrorMotor, Motor

CASO = Path(pattern=r"^caso[0-9]+$")
ID = Path(pattern=r"^[a-z][a-z0-9_]*$")

router = APIRouter(prefix="/api/casos/{caso}")


def obtener_motor(request: Request) -> Motor:
    return request.app.state.motor


def consultar(motor: Motor, meta: str):
    try:
        return motor.consultar(meta)
    except ErrorMotor as error:
        raise HTTPException(status_code=503, detail="La base de conocimiento no pudo resolver la consulta") from error


@router.get("/enfermedades")
def enfermedades(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    candidatas = consultar(motor, f"candidata({caso}, E)")
    compatibles = consultar(motor, f"compatible({caso}, E, Ev)")
    return {
        "caso": caso,
        "candidatas": [f["E"] for f in candidatas],
        "compatibles": [{"enfermedad": f["E"], "evidencias": f["Ev"]} for f in compatibles],
    }


@router.get("/evidencias")
def evidencias(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    filas = consultar(
        motor,
        f"evidencia({caso}, Id, Tipo, Tema, Valor, Texto), descubierto({caso}, Id)",
    )
    return {
        "caso": caso,
        "evidencias": [
            {"id": f["Id"], "tipo": f["Tipo"], "tema": f["Tema"], "valor": f["Valor"], "texto": f["Texto"]}
            for f in filas
        ],
    }


@router.post("/revelar/{hallazgo}")
def revelar(caso: str = CASO, hallazgo: str = ID, motor: Motor = Depends(obtener_motor)):
    consultar(motor, f"revelar({caso}, {hallazgo})")
    return {"caso": caso, "revelado": hallazgo}


@router.post("/reiniciar")
def reiniciar(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    consultar(motor, f"reiniciar({caso})")
    return {"caso": caso, "reiniciado": True}


@router.get("/contradicciones")
def contradicciones(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    filas = consultar(motor, f"contradiccion({caso}, A, B)")
    return {"caso": caso, "contradicciones": [{"a": f["A"], "b": f["B"]} for f in filas]}


@router.get("/diagnostico")
def diagnostico(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    probable = consultar(motor, f"diagnostico_probable({caso}, E)")
    niveles = consultar(motor, f"probabilidad({caso}, E, Nivel)")
    return {
        "caso": caso,
        "diagnostico": probable[0]["E"] if probable else None,
        "probabilidades": [{"enfermedad": f["E"], "nivel": f["Nivel"]} for f in niveles],
    }


@router.get("/medicamentos")
def medicamentos(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    seguros = consultar(motor, f"med_seguro({caso}, M)")
    descartados = consultar(motor, f"med_descartado({caso}, M, Motivo)")
    alternativas = consultar(motor, f"alternativa({caso}, D, A)")
    return {
        "caso": caso,
        "seguros": [f["M"] for f in seguros],
        "descartados": [{"medicamento": f["M"], "motivo": f["Motivo"]} for f in descartados],
        "alternativas": [{"descartado": f["D"], "alterno": f["A"]} for f in alternativas],
    }
