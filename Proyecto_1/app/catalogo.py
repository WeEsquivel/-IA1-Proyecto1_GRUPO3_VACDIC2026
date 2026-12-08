"""Edición de prolog/medicamentos.pl línea por línea.

Solo se tocan las líneas del medicamento que cambia.

Supone que cada hecho medicamento/6, indicado/2, alternativa_de/2 y requiere_medico/1 está en una sola línea.
"""
import re

from app.prolog_io import atomo, cadena, lista_atomos, lista_cadenas

_ID = r"[a-z][a-z0-9_]*"
RE_MEDICAMENTO = re.compile(rf"^medicamento\(\s*({_ID})\s*,")
RE_INDICADO = re.compile(rf"^indicado\(\s*({_ID})\s*,\s*({_ID})\s*\)\s*\.")
RE_ALTERNATIVA = re.compile(rf"^alternativa_de\(\s*({_ID})\s*,\s*({_ID})\s*\)\s*\.")
RE_REQUIERE = re.compile(rf"^requiere_medico\(\s*({_ID})\s*\)\s*\.")
RE_DIVISOR = re.compile(r"^%\s*[-=]{3,}")
CODIFICACION = ":- encoding(utf8)."
MARCA = "% Agregado desde el módulo administrativo"


def linea_medicamento(m: dict) -> str:
    return (
        f"medicamento({atomo(m['id'])}, {cadena(m['principio'])}, "
        f"{lista_cadenas(m['indicaciones'])}, {lista_atomos(m['contraindicaciones'])}, "
        f"{lista_atomos(m['interacciones'])}, {cadena(m['dosis'])})."
    )


class Catalogo:
    def __init__(self, texto: str):
        self.eol = "\r\n" if "\r\n" in texto else "\n"
        lineas = re.split(r"\r\n|\n", texto)
        self.final = lineas[-1] == ""
        if self.final:
            lineas.pop()
        self.lineas = lineas

    def a_texto(self) -> str:
        lineas = self.lineas
        # Sin esta directiva los acentos se corrompen si el sistema no usa UTF-8
        # (por ejemplo, dentro de un contenedor Docker con LANG=C).
        if not any(l.strip().startswith(":- encoding(") for l in lineas):
            lineas = [CODIFICACION, *lineas]
        return self.eol.join(lineas) + (self.eol if self.final else "")

    # ---- búsqueda ----
    def _ultimo(self, predicado):
        encontrado = None
        for i, linea in enumerate(self.lineas):
            if predicado(linea):
                encontrado = i
        return encontrado

    def indice(self, id_med: str):
        for i, linea in enumerate(self.lineas):
            m = RE_MEDICAMENTO.match(linea)
            if m and m.group(1) == id_med:
                return i
        return None

    def existe(self, id_med: str) -> bool:
        return self.indice(id_med) is not None

    # ---- operaciones ----
    def crear(self, m: dict) -> None:
        ultimo = self._ultimo(lambda l: RE_MEDICAMENTO.match(l))
        nuevo = ["", MARCA, linea_medicamento(m)]
        if ultimo is None:
            self.lineas.extend(nuevo)
        else:
            self.lineas[ultimo + 1:ultimo + 1] = nuevo
        self._sincronizar(m)

    def actualizar(self, m: dict) -> None:
        i = self.indice(m["id"])
        self.lineas[i] = linea_medicamento(m)  # los comentarios de arriba no se tocan
        self._sincronizar(m)

    def eliminar(self, id_med: str) -> None:
        i = self.indice(id_med)
        inicio = i
        # Comentarios pegados justo encima (la fuente del medicamento), sin tocar los divisores.
        while (inicio > 0 and self.lineas[inicio - 1].lstrip().startswith("%")
               and not RE_DIVISOR.match(self.lineas[inicio - 1].lstrip())):
            inicio -= 1
        del self.lineas[inicio:i + 1]
        if 0 < inicio < len(self.lineas) and not self.lineas[inicio - 1] and not self.lineas[inicio]:
            del self.lineas[inicio]
        self.lineas = [
            l for l in self.lineas
            if not ((m := RE_INDICADO.match(l)) and m.group(2) == id_med)
            and not ((m := RE_ALTERNATIVA.match(l)) and m.group(1) == id_med)
            and not ((m := RE_REQUIERE.match(l)) and m.group(1) == id_med)
        ]

    # ---- hechos relacionados ----
    def _sincronizar(self, m: dict) -> None:
        id_med = m["id"]

        # indicado(Enf, Med)
        actuales = [r.group(1) for l in self.lineas if (r := RE_INDICADO.match(l)) and r.group(2) == id_med]
        deseadas = list(m["indicado_para"])
        self.lineas = [
            l for l in self.lineas
            if not ((r := RE_INDICADO.match(l)) and r.group(2) == id_med and r.group(1) not in deseadas)
        ]
        for enf in deseadas:
            if enf in actuales:
                continue
            nueva = f"indicado({atomo(enf)}, {id_med})."
            pos = self._ultimo(lambda l, e=enf: (r := RE_INDICADO.match(l)) and r.group(1) == e)
            if pos is not None:
                self.lineas.insert(pos + 1, nueva)
                continue
            pos = self._ultimo(lambda l: RE_INDICADO.match(l))
            if pos is not None:
                self.lineas[pos + 1:pos + 1] = ["", nueva]
            else:
                self.lineas.extend(["", nueva])

        # alternativa_de(Med, Otro)
        actuales = [r.group(2) for l in self.lineas if (r := RE_ALTERNATIVA.match(l)) and r.group(1) == id_med]
        deseadas = list(m["alternativas"])
        self.lineas = [
            l for l in self.lineas
            if not ((r := RE_ALTERNATIVA.match(l)) and r.group(1) == id_med and r.group(2) not in deseadas)
        ]
        for otro in deseadas:
            if otro in actuales:
                continue
            nueva = f"alternativa_de({id_med}, {atomo(otro)})."
            pos = self._ultimo(lambda l: RE_ALTERNATIVA.match(l))
            if pos is not None:
                self.lineas.insert(pos + 1, nueva)
            else:
                self.lineas.extend(["", nueva])

        # requiere_medico(Med)
        existe = any((r := RE_REQUIERE.match(l)) and r.group(1) == id_med for l in self.lineas)
        if m["requiere_medico"] and not existe:
            nueva = f"requiere_medico({id_med})."
            pos = self._ultimo(lambda l: RE_REQUIERE.match(l))
            if pos is not None:
                self.lineas.insert(pos + 1, nueva)
            else:
                self.lineas.extend(["", nueva])
        elif not m["requiere_medico"] and existe:
            self.lineas = [
                l for l in self.lineas
                if not ((r := RE_REQUIERE.match(l)) and r.group(1) == id_med)
            ]
