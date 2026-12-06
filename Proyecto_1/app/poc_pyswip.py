from pathlib import Path

from pyswip import Prolog

RAIZ = Path(__file__).resolve().parent.parent


def main():
    prolog = Prolog()
    prolog.consult((RAIZ / "prolog" / "prueba.pl").as_posix())
    candidatas = [r["E"] for r in prolog.query("enfermedad(caso1, E)")]
    mejor = next(prolog.query("mejor(caso1, E)"))["E"]
    print("Candidatas:", candidatas)
    print("Mejor:", mejor)


if __name__ == "__main__":
    main()
