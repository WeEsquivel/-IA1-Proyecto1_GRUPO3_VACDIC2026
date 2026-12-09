// Administración: pestañas de Medicamentos y Base de conocimiento.
(function () {
  "use strict";

  const API = "/api/admin";
  const CAMPOS = {
    id: "Id",
    principio: "Principio activo",
    indicaciones: "Indicaciones",
    contraindicaciones: "Contraindicaciones",
    interacciones: "Interacciones",
    dosis: "Dosis",
    indicado_para: "Indicado para",
    alternativas: "Alternativas",
  };

  function el(etiqueta, contenido, clase, atributos) {
    const nodo = document.createElement(etiqueta);
    if (contenido !== undefined && contenido !== null) nodo.textContent = contenido;
    if (clase) nodo.className = clase;
    if (atributos) Object.keys(atributos).forEach(function (k) { nodo.setAttribute(k, atributos[k]); });
    return nodo;
  }

  const PARTES = {
    nombre: "Nombre", motivo: "Motivo", edad: "Edad", peso_kg: "Peso", embarazo: "Embarazo",
    alergias: "Alergias", cronicas: "Enfermedades crónicas", medicamentos_actuales: "Medicamentos actuales",
    tipo: "Tipo", tema: "Tema", valor: "Valor", texto: "Texto", dia: "Día", quien: "Quién",
    paciente: "Paciente", enfermedades: "Enfermedades", evidencias: "Evidencias",
    antecedentes: "Antecedentes", declaraciones: "Declaraciones",
  };

  function mensajeDeError(datos) {
    const detalle = datos && datos.detail;
    if (typeof detalle === "string") return detalle;
    if (Array.isArray(detalle)) {
      const campos = [];
      detalle.forEach(function (d) {
        const loc = (d.loc || []).filter(function (parte) { return parte !== "body"; });
        let nombre;
        if (d.type === "value_error" && !loc.length) {
          nombre = String(d.msg).replace(/^Value error, /, "");
        } else {
          const texto = loc.map(function (parte) {
            return typeof parte === "number" ? "fila " + (parte + 1) : (CAMPOS[parte] || PARTES[parte] || parte);
          });
          nombre = texto.length ? texto.join(" · ") : "algún campo";
        }
        if (campos.indexOf(nombre) < 0) campos.push(nombre);
      });
      const soloMensajes = detalle.every(function (d) { return d.type === "value_error" && !(d.loc || []).filter(function (p) { return p !== "body"; }).length; });
      return soloMensajes ? campos.join(". ") + "." : "Revisa estos campos: " + campos.join(", ") + ".";
    }
    return "No se pudo completar la solicitud.";
  }

  async function llamar(url, metodo, cuerpo) {
    const opciones = { method: metodo || "GET", headers: {} };
    if (cuerpo !== undefined) {
      opciones.headers["Content-Type"] = "application/json";
      opciones.body = JSON.stringify(cuerpo);
    }
    let respuesta;
    try {
      respuesta = await fetch(url, opciones);
    } catch (error) {
      throw new Error("Sin conexión con el servidor.");
    }
    let datos = null;
    try { datos = await respuesta.json(); } catch (error) { /* sin cuerpo */ }
    if (!respuesta.ok) {
      throw new Error(respuesta.status === 503 ? "La base de conocimiento no está disponible." : mensajeDeError(datos));
    }
    return datos;
  }

  // "Hipertensión arterial" -> "hipertension_arterial" (formato Prolog)
  function aAtomo(texto) {
    return texto.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "");
  }
  function listaDeAtomos(texto) {
    return texto.split(/[,\n]/).map(aAtomo).filter(Boolean);
  }
  function listaDeLineas(texto) {
    return texto.split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
  }

  function prepararSeccion(id) {
    const seccion = document.getElementById(id);
    if (!seccion) return null;
    seccion.querySelectorAll(".vacio-caja").forEach(function (p) { p.remove(); });
    return seccion;
  }

  /* ------------------------------------------------------------ Medicamentos */

  function iniciarMedicamentos() {
    const seccion = prepararSeccion("vista-medicamentos");
    if (!seccion) return;

    let estado = { medicamentos: [], enfermedades: [] };
    const raiz = el("div", undefined, "adm");
    const barra = el("div", undefined, "adm-barra");
    const total = el("p", "", "adm-total");
    const nuevo = el("button", "Nuevo medicamento", "boton", { type: "button" });
    barra.append(total, nuevo);
    const aviso = el("p", "", "adm-aviso", { role: "status", hidden: "" });
    const formulario = el("div", undefined, "adm-formulario");
    const tabla = el("div", undefined, "adm-tabla-caja");
    raiz.append(barra, aviso, formulario, tabla);
    seccion.appendChild(raiz);

    function decir(mensaje, esError) {
      aviso.textContent = mensaje || "";
      aviso.hidden = !mensaje;
      aviso.className = "adm-aviso" + (esError ? " error" : "");
      aviso.setAttribute("role", esError ? "alert" : "status");
    }

    function nombreDeEnfermedad(id) {
      const e = estado.enfermedades.find(function (x) { return x.id === id; });
      return e ? e.nombre : id;
    }

    function pintarTabla() {
      total.textContent = estado.medicamentos.length + " medicamentos en el catálogo";
      tabla.replaceChildren();
      if (!estado.medicamentos.length) {
        tabla.appendChild(el("p", "Todavía no hay medicamentos registrados.", "vacio"));
        return;
      }
      const t = el("table", undefined, "adm-tabla");
      const cabecera = el("tr");
      ["Medicamento", "Indicado para", "Requiere médico", ""].forEach(function (c) { cabecera.appendChild(el("th", c, undefined, { scope: "col" })); });
      t.appendChild(el("thead")).appendChild(cabecera);
      const cuerpo = el("tbody");
      estado.medicamentos.forEach(function (m) {
        const fila = el("tr");
        const nombre = el("td");
        nombre.append(el("strong", m.principio), el("span", m.id, "adm-id"));
        const dolencias = m.indicado_para.map(nombreDeEnfermedad).join(", ");
        const acciones = el("td", undefined, "adm-acciones");
        const editar = el("button", "Editar", "boton claro", { type: "button", "aria-label": "Editar " + m.principio });
        const borrar = el("button", "Eliminar", "boton claro peligro", { type: "button", "aria-label": "Eliminar " + m.principio });
        editar.addEventListener("click", function () { abrirFormulario(m); });
        borrar.addEventListener("click", function () { eliminar(m); });
        acciones.append(editar, borrar);
        fila.append(nombre, el("td", dolencias || "—"), el("td", m.requiere_medico ? "Sí" : "No"), acciones);
        cuerpo.appendChild(fila);
      });
      t.appendChild(cuerpo);
      tabla.replaceChildren(el("div", undefined, "adm-desplazable"));
      tabla.firstChild.appendChild(t);
    }

    async function cargar() {
      try {
        estado = await llamar(API + "/medicamentos");
        pintarTabla();
      } catch (error) {
        tabla.replaceChildren(el("p", error.message, "error"));
      }
    }

    function campo(etiqueta, control, ayuda) {
      const bloque = el("div", undefined, "adm-campo");
      const rotulo = el("label", etiqueta);
      if (control.id) rotulo.setAttribute("for", control.id);
      bloque.append(rotulo, control);
      if (ayuda) bloque.appendChild(el("small", ayuda, "adm-ayuda"));
      return bloque;
    }

    function abrirFormulario(m) {
      decir("");
      const edicion = Boolean(m);
      const datos = m || { id: "", principio: "", indicaciones: [], contraindicaciones: [], interacciones: [], dosis: "", indicado_para: [], alternativas: [], requiere_medico: false };

      const id = el("input", undefined, undefined, { id: "adm-id", type: "text", maxlength: "60", autocomplete: "off" });
      id.value = datos.id;
      if (edicion) id.readOnly = true;
      const principio = el("input", undefined, undefined, { id: "adm-principio", type: "text", maxlength: "120" });
      principio.value = datos.principio;
      const indicaciones = el("textarea", undefined, undefined, { id: "adm-indicaciones", rows: "3" });
      indicaciones.value = datos.indicaciones.join("\n");
      const contra = el("input", undefined, undefined, { id: "adm-contra", type: "text" });
      contra.value = datos.contraindicaciones.join(", ");
      const interacciones = el("input", undefined, undefined, { id: "adm-interacciones", type: "text" });
      interacciones.value = datos.interacciones.join(", ");
      const dosis = el("textarea", undefined, undefined, { id: "adm-dosis", rows: "2" });
      dosis.value = datos.dosis;
      const alternativas = el("input", undefined, undefined, { id: "adm-alternativas", type: "text" });
      alternativas.value = datos.alternativas.join(", ");

      const marcas = el("div", undefined, "adm-marcas");
      estado.enfermedades.forEach(function (e) {
        const rotulo = el("label", undefined, "adm-marca");
        const caja = el("input", undefined, undefined, { type: "checkbox", value: e.id });
        caja.checked = datos.indicado_para.indexOf(e.id) >= 0;
        rotulo.append(caja, document.createTextNode(" " + e.nombre));
        marcas.appendChild(rotulo);
      });
      if (!estado.enfermedades.length) marcas.appendChild(el("span", "Todavía no hay enfermedades cargadas.", "vacio"));

      const requiere = el("input", undefined, undefined, { id: "adm-requiere", type: "checkbox" });
      requiere.checked = datos.requiere_medico;
      const rotuloRequiere = el("label", undefined, "adm-marca");
      rotuloRequiere.append(requiere, document.createTextNode(" Solo se recomienda con valoración médica"));

      const error = el("p", "", "adm-aviso error", { role: "alert", hidden: "" });
      const guardar = el("button", edicion ? "Guardar cambios" : "Crear medicamento", "boton", { type: "button" });
      const cancelar = el("button", "Cancelar", "boton claro", { type: "button" });
      cancelar.addEventListener("click", function () { formulario.replaceChildren(); });

      guardar.addEventListener("click", async function () {
        const cuerpo = {
          principio: principio.value.trim(),
          indicaciones: listaDeLineas(indicaciones.value),
          contraindicaciones: listaDeAtomos(contra.value),
          interacciones: listaDeAtomos(interacciones.value),
          dosis: dosis.value.trim(),
          indicado_para: Array.prototype.map.call(marcas.querySelectorAll("input:checked"), function (c) { return c.value; }),
          alternativas: listaDeAtomos(alternativas.value),
          requiere_medico: requiere.checked,
        };
        const idFinal = edicion ? datos.id : aAtomo(id.value);
        const faltan = [];
        if (!idFinal) faltan.push("Id");
        if (!cuerpo.principio) faltan.push("Principio activo");
        if (!cuerpo.indicaciones.length) faltan.push("Indicaciones");
        if (!cuerpo.dosis) faltan.push("Dosis");
        if (faltan.length) { error.textContent = "Completa: " + faltan.join(", ") + "."; error.hidden = false; return; }
        guardar.disabled = true;
        try {
          if (edicion) await llamar(API + "/medicamentos/" + encodeURIComponent(datos.id), "PUT", cuerpo);
          else await llamar(API + "/medicamentos", "POST", Object.assign({ id: idFinal }, cuerpo));
          formulario.replaceChildren();
          await cargar();
          decir(edicion ? "Cambios guardados." : "Medicamento creado.");
        } catch (e) {
          error.textContent = e.message;
          error.hidden = false;
          guardar.disabled = false;
        }
      });

      const rejilla = el("div", undefined, "adm-rejilla");
      rejilla.append(
        campo("Id", id, edicion ? "El id no se puede cambiar." : "Minúsculas, sin acentos ni espacios (por ejemplo, ibuprofeno)."),
        campo("Principio activo", principio),
        campo("Indicaciones", indicaciones, "Una por línea."),
        campo("Dosis de referencia (adultos)", dosis),
        campo("Contraindicaciones", contra, "Separadas por comas. Se convierten al formato de Prolog (hipertension_arterial)."),
        campo("Interacciones", interacciones, "Medicamentos con los que choca, separados por comas (por ejemplo, enalapril, warfarina)."),
      );
      const relaciones = el("div", undefined, "adm-campo");
      relaciones.append(el("span", "Indicado para", "adm-rotulo"), marcas);
      const alternativa = campo("Alternativas", alternativas, "Ids de otros medicamentos del catálogo que lo reemplazan si se descarta.");
      const pie = el("div", undefined, "adm-pie");
      pie.append(guardar, cancelar);
      const caja = el("section", undefined, "adm-caja");
      caja.append(el("h4", edicion ? "Editar " + datos.principio : "Nuevo medicamento"), rejilla, relaciones, alternativa, rotuloRequiere, error, pie);
      formulario.replaceChildren(caja);
      (edicion ? principio : id).focus();
    }

    async function eliminar(m) {
      if (!window.confirm("¿Eliminar " + m.principio + " del catálogo? Se quita también de sus indicaciones.")) return;
      try {
        await llamar(API + "/medicamentos/" + encodeURIComponent(m.id), "DELETE");
        await cargar();
        decir(m.principio + " eliminado.");
      } catch (error) {
        decir(error.message, true);
      }
    }

    nuevo.addEventListener("click", function () { abrirFormulario(null); });
    cargar();
  }

  /* ------------------------------------------------------------ Base de conocimiento */

  function iniciarConocimiento() {
    const seccion = prepararSeccion("vista-conocimiento");
    if (!seccion) return;

    const raiz = el("div", undefined, "adm");
    const archivos = el("p", "", "adm-archivos");
    const lista = el("div", undefined, "adm-chips", { role: "group", "aria-label": "Hechos cargados" });
    const detalle = el("div", undefined, "adm-detalle");
    const reglas = el("details", undefined, "adm-reglas");
    const resumen = el("summary", "Reglas (reglas.pl)");
    const codigo = el("pre", "Cargando…");
    reglas.append(resumen, codigo);
    raiz.append(archivos, lista, detalle, reglas);
    seccion.appendChild(raiz);

    function valor(v) {
      return Array.isArray(v) ? v.join(", ") : String(v);
    }

    async function mostrar(predicado, boton) {
      lista.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b === boton)); });
      detalle.replaceChildren(el("p", "Cargando…", "vacio"));
      try {
        const d = await llamar(API + "/conocimiento/hechos/" + encodeURIComponent(predicado));
        detalle.replaceChildren();
        const titulo = d.predicado + "/" + d.columnas.length + ": " + d.total + (d.total === 1 ? " hecho" : " hechos");
        detalle.appendChild(el("h4", titulo));
        if (!d.filas.length) { detalle.appendChild(el("p", "No hay hechos de este tipo cargados.", "vacio")); return; }
        const t = el("table", undefined, "adm-tabla");
        const cab = el("tr");
        d.columnas.forEach(function (c) { cab.appendChild(el("th", c, undefined, { scope: "col" })); });
        t.appendChild(el("thead")).appendChild(cab);
        const cuerpo = el("tbody");
        d.filas.forEach(function (fila) {
          const tr = el("tr");
          fila.forEach(function (celda) { const texto = valor(celda); tr.appendChild(el("td", texto, "adm-celda", { title: texto })); });
          cuerpo.appendChild(tr);
        });
        t.appendChild(cuerpo);
        const marco = el("div", undefined, "adm-desplazable");
        marco.appendChild(t);
        detalle.appendChild(marco);
        if (d.total > d.filas.length) detalle.appendChild(el("p", "Se muestran los primeros " + d.filas.length + " de " + d.total + ".", "adm-ayuda"));
      } catch (error) {
        detalle.replaceChildren(el("p", error.message, "error"));
      }
    }

    async function cargar() {
      try {
        const d = await llamar(API + "/conocimiento");
        archivos.textContent = "Archivos cargados: " + (d.archivos.length ? d.archivos.join(", ") : "ninguno") + ".";
        d.hechos.forEach(function (h) {
          const boton = el("button", h.predicado + " (" + h.total + ")", "adm-chip", { type: "button", "aria-pressed": "false" });
          if (!h.total) boton.classList.add("vacio-chip");
          boton.addEventListener("click", function () { mostrar(h.predicado, boton); });
          lista.appendChild(boton);
        });
      } catch (error) {
        archivos.textContent = "";
        lista.replaceChildren(el("p", error.message, "error"));
      }
    }

    let reglasCargadas = false;
    reglas.addEventListener("toggle", async function () {
      if (!reglas.open || reglasCargadas) return;
      try {
        const d = await llamar(API + "/conocimiento/reglas");
        codigo.textContent = d.existe ? d.contenido : "Todavía no existe reglas.pl.";
        reglasCargadas = true;
      } catch (error) {
        codigo.textContent = error.message;
      }
    });

    cargar();
  }

  // Lo usa admin_casos.js para no repetir estos ayudantes.
  window.Admin = { API: API, el: el, llamar: llamar, aAtomo: aAtomo, prepararSeccion: prepararSeccion };

  iniciarMedicamentos();
  iniciarConocimiento();
})();
