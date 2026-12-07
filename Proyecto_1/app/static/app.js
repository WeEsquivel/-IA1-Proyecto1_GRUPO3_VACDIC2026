async function pedir(url, opciones) {
  const respuesta = await fetch(url, opciones);
  if (!respuesta.ok) {
    throw new Error(respuesta.status === 503
      ? "La base de conocimiento no está disponible."
      : "No se pudo completar la solicitud.");
  }
  return respuesta.json();
}

function texto(elemento, valor) {
  elemento.textContent = valor;
  return elemento;
}

function crear(etiqueta, contenido, clase) {
  const elemento = document.createElement(etiqueta);
  if (contenido !== undefined) elemento.textContent = contenido;
  if (clase) elemento.className = clase;
  return elemento;
}

const SITUACIONES = {
  sin_iniciar: "Sin iniciar",
  en_investigacion: "En investigación",
  resuelto: "Resuelto",
};

let casosPendientes = null;

function obtenerCasos() {
  if (!casosPendientes) casosPendientes = pedir("/api/casos");
  return casosPendientes;
}

function situacionDe(caso) {
  return SITUACIONES[caso.estado] ? caso.estado : "sin_iniciar";
}

function tarjetaDeCaso(caso) {
  const estado = situacionDe(caso);
  const tarjeta = crear("article", undefined, "tarjeta");
  const texto = crear("div", undefined, "texto");
  texto.append(crear("span", SITUACIONES[estado], "situacion " + estado.replace("_", "-")), crear("h3", caso.nombre));
  if (caso.motivo) texto.appendChild(crear("p", caso.motivo));
  const enlace = crear("a", estado === "en_investigacion" ? "Continuar caso" : "Abrir caso", estado === "en_investigacion" ? "boton" : "boton claro");
  enlace.href = "/consulta/" + caso.id;
  tarjeta.append(texto, enlace);
  return tarjeta;
}

async function pintarCasos(destino, filtro, limite) {
  destino.replaceChildren(crear("p", "Cargando casos...", "vacio"));
  try {
    const datos = await obtenerCasos();
    destino.replaceChildren();
    let casos = datos.casos;
    if (filtro && filtro !== "todos") {
      casos = casos.filter(function (caso) { return situacionDe(caso) === filtro; });
    }
    if (limite) casos = casos.slice(0, limite);
    if (!casos.length) {
      destino.appendChild(crear("p", datos.casos.length ? "No hay casos con ese estado." : "Todavía no hay casos cargados.", "vacio"));
      return;
    }
    casos.forEach(function (caso) { destino.appendChild(tarjetaDeCaso(caso)); });
  } catch (error) {
    destino.replaceChildren(crear("p", error.message, "error"));
  }
}

async function pintarCasoEnCurso() {
  const enlace = document.getElementById("en-curso");
  try {
    const datos = await obtenerCasos();
    const activo = datos.casos.find(function (c) { return c.estado === "en_investigacion"; });
    if (!activo) return;
    texto(document.getElementById("en-curso-nombre"), activo.nombre);
    enlace.href = "/consulta/" + activo.id;
    enlace.hidden = false;
  } catch (error) {
    enlace.hidden = true;
  }
}

async function comprobarServicio() {
  const aviso = document.getElementById("estado");
  try {
    await pedir("/salud");
  } catch (error) {
    texto(aviso, "Sin conexión con el servidor");
    aviso.hidden = false;
  }
}

function activarMenuMovil() {
  const menu = document.getElementById("menu");
  const velo = document.getElementById("velo");
  function alternar(abierto) {
    menu.classList.toggle("abierto", abierto);
    velo.hidden = !abierto;
  }
  document.getElementById("abrir-menu").addEventListener("click", function () { alternar(true); });
  document.getElementById("cerrar-menu").addEventListener("click", function () { alternar(false); });
  velo.addEventListener("click", function () { alternar(false); });
}

activarMenuMovil();
comprobarServicio();
pintarCasoEnCurso();
