// Administración: pestaña de Casos clínicos.
(function () {
  "use strict";

  const A = window.Admin;
  if (!A) return;
  const el = A.el;
  const API = A.API + "/casos";

  const FILAS = { enfermedades: 4, evidencias: 10, antecedentes: 5, declaraciones: 5 };
  const TIPOS = [["sintoma", "Síntoma"], ["signo", "Signo"], ["prueba", "Prueba"]];
  const QUIEN = [["paciente", "Paciente"], ["familiar", "Familiar"]];
  function listaDeAtomos(texto) {
    return texto.split(/[,\n]/).map(A.aAtomo).filter(Boolean);
  }

  function valorDe(texto) {
    const limpio = texto.trim();
    return /^-?[0-9]+([.][0-9]+)?$/.test(limpio) ? limpio : A.aAtomo(limpio);
  }

  function entrada(tipo, valor, atributos) {
    const nodo = el("input", undefined, undefined, Object.assign({ type: tipo || "text" }, atributos || {}));
    if (valor !== undefined && valor !== null) nodo.value = valor;
    return nodo;
  }

  function selector(opciones, valor, etiqueta) {
    const nodo = el("select", undefined, undefined, { "aria-label": etiqueta });
    opciones.forEach(function (o) {
      const op = el("option", o[1], undefined, { value: o[0] });
      if (o[0] === valor) op.selected = true;
      nodo.appendChild(op);
    });
    return nodo;
  }

  function campo(etiqueta, control, ayuda) {
    const bloque = el("div", undefined, "adm-campo");
    bloque.append(el("span", etiqueta, "adm-rotulo"), control);
    if (ayuda) bloque.appendChild(el("small", ayuda, "adm-ayuda"));
    return bloque;
  }

  function grupo(titulo, ayuda) {
    const nodo = el("fieldset", undefined, "adm-grupo");
    nodo.appendChild(el("legend", titulo));
    if (ayuda) nodo.appendChild(el("p", ayuda, "adm-ayuda"));
    return nodo;
  }

  function filaVacia(n) {
    return Array.from({ length: n });
  }

  function iniciarCasos() {
    const seccion = A.prepararSeccion("vista-casos");
    if (!seccion) return;

    let lista = [];
    const raiz = el("div", undefined, "adm");
    const barra = el("div", undefined, "adm-barra");
    const total = el("p", "", "adm-total");
    const nuevo = el("button", "Nuevo caso", "boton", { type: "button" });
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
    }

    function pintarTabla() {
      total.textContent = lista.length === 1 ? "1 caso" : lista.length + " casos";
      if (!lista.length) { tabla.replaceChildren(el("p", "Todavía no hay casos registrados.", "vacio-caja")); return; }
      const t = el("table", undefined, "adm-tabla");
      const cab = el("tr");
      ["Caso", "Motivo de consulta", ""].forEach(function (c) { cab.appendChild(el("th", c, undefined, { scope: "col" })); });
      t.appendChild(el("thead")).appendChild(cab);
      const cuerpo = el("tbody");
      lista.forEach(function (c) {
        const fila = el("tr");
        const celda = el("td");
        celda.append(el("strong", c.nombre), el("span", c.id, "adm-id"));
        const acciones = el("td", undefined, "adm-acciones");
        const editar = el("button", "Editar", "boton claro", { type: "button", "aria-label": "Editar " + c.nombre });
        editar.addEventListener("click", function () { editarCaso(c.id); });
        acciones.appendChild(editar);
        fila.append(celda, el("td", c.motivo, "adm-celda"), acciones);
        cuerpo.appendChild(fila);
      });
      t.appendChild(cuerpo);
      const caja = el("div", undefined, "adm-desplazable");
      caja.appendChild(t);
      tabla.replaceChildren(caja);
    }

    async function cargar() {
      try {
        lista = (await A.llamar(API)).casos;
        pintarTabla();
      } catch (error) {
        tabla.replaceChildren(el("p", error.message, "error"));
      }
    }

    async function editarCaso(id) {
      decir("");
      try {
        abrirFormulario(await A.llamar(API + "/" + encodeURIComponent(id)));
      } catch (error) {
        decir(error.message, true);
      }
    }

    function abrirFormulario(caso) {
      decir("");
      const edicion = Boolean(caso);
      const d = caso || {
        id: "", nombre: "", motivo: "",
        paciente: { nombre: "", edad: "", peso_kg: "", embarazo: "no", alergias: [], cronicas: [], medicamentos_actuales: [] },
        enfermedades: [], evidencias: [], antecedentes: [], declaraciones: [],
      };

      const idCaso = entrada("text", d.id, { maxlength: "10", autocomplete: "off", placeholder: "caso4" });
      if (edicion) idCaso.readOnly = true;
      const nombre = entrada("text", d.nombre, { maxlength: "120" });
      const motivo = el("textarea", undefined, undefined, { rows: "2", maxlength: "400" });
      motivo.value = d.motivo;

      const p = d.paciente || {};
      const pNombre = entrada("text", p.nombre, { maxlength: "120" });
      const pEdad = entrada("number", p.edad, { min: "0", max: "120" });
      const pPeso = entrada("number", p.peso_kg, { min: "1", max: "400", step: "0.1" });
      const pEmbarazo = selector([["no", "No"], ["si", "Sí"]], p.embarazo, "Embarazo");
      const pAlergias = entrada("text", (p.alergias || []).join(", "));
      const pCronicas = entrada("text", (p.cronicas || []).join(", "));
      const pMeds = entrada("text", (p.medicamentos_actuales || []).join(", "));

      // Filas repetidas. Cada una guarda su id: el de los datos que ya existen o uno nuevo.
      const enfermedades = filaVacia(FILAS.enfermedades).map(function (_, i) {
        const e = d.enfermedades[i] || {};
        const nombreE = entrada("text", e.nombre, { maxlength: "120", "aria-label": "Nombre de la enfermedad " + (i + 1) });
        return { id: e.id || "", nombre: nombreE };
      });
      const evidencias = filaVacia(FILAS.evidencias).map(function (_, i) {
        const e = d.evidencias[i] || {};
        return {
          id: e.id || "e" + (i + 1),
          tipo: selector(TIPOS, e.tipo || "sintoma", "Tipo de la evidencia " + (i + 1)),
          tema: entrada("text", e.tema, { "aria-label": "Tema de la evidencia " + (i + 1), placeholder: "fiebre" }),
          valor: entrada("text", e.valor, { "aria-label": "Valor de la evidencia " + (i + 1), placeholder: "si" }),
          texto: entrada("text", e.texto, { maxlength: "400", "aria-label": "Texto de la evidencia " + (i + 1) }),
          dia: entrada("number", e.dia === null || e.dia === undefined ? "" : e.dia, { min: "0", max: "365", "aria-label": "Día de inicio de la evidencia " + (i + 1) }),
        };
      });
      const antecedentes = filaVacia(FILAS.antecedentes).map(function (_, i) {
        const a = d.antecedentes[i] || {};
        return {
          id: a.id || "a" + (i + 1),
          tema: entrada("text", a.tema, { "aria-label": "Tema del antecedente " + (i + 1) }),
          valor: entrada("text", a.valor, { "aria-label": "Valor del antecedente " + (i + 1) }),
          texto: entrada("text", a.texto, { maxlength: "400", "aria-label": "Texto del antecedente " + (i + 1) }),
        };
      });
      const declaraciones = filaVacia(FILAS.declaraciones).map(function (_, i) {
        const x = d.declaraciones[i] || {};
        return {
          id: x.id || "d" + (i + 1),
          quien: selector(QUIEN, x.quien || "paciente", "Quién declara " + (i + 1)),
          tema: entrada("text", x.tema, { "aria-label": "Tema de la declaración " + (i + 1) }),
          valor: entrada("text", x.valor, { "aria-label": "Valor de la declaración " + (i + 1) }),
          texto: entrada("text", x.texto, { maxlength: "400", "aria-label": "Texto de la declaración " + (i + 1) }),
        };
      });

      function pintarFilas(titulo, ayuda, columnas, filas, celdas) {
        const g = grupo(titulo, ayuda);
        const cab = el("div", undefined, "adm-fila adm-fila-cab " + columnas.clase);
        columnas.nombres.forEach(function (c) { cab.appendChild(el("span", c)); });
        g.appendChild(cab);
        filas.forEach(function (f) {
          const fila = el("div", undefined, "adm-fila " + columnas.clase);
          celdas(f).forEach(function (c) { fila.appendChild(c); });
          g.appendChild(fila);
        });
        return g;
      }

      const gEnfermedades = pintarFilas(
        "Enfermedades candidatas", "Son 4 por caso. Los criterios que las relacionan con los hallazgos se escriben en el archivo del caso.",
        { clase: "una", nombres: ["Nombre"] }, enfermedades, function (f) { return [f.nombre]; });
      const gEvidencias = pintarFilas(
        "Evidencias", "Son 10 por caso: síntomas, signos y pruebas. El valor es si, no, un número o una palabra (positivo). El día coloca el hallazgo en la línea temporal.",
        { clase: "evidencia", nombres: ["Tipo", "Tema", "Valor", "Texto", "Día"] }, evidencias,
        function (f) { return [f.tipo, f.tema, f.valor, f.texto, f.dia]; });
      const gAntecedentes = pintarFilas(
        "Antecedentes", "Son 5 por caso.",
        { clase: "antecedente", nombres: ["Tema", "Valor", "Texto"] }, antecedentes,
        function (f) { return [f.tema, f.valor, f.texto]; });
      const gDeclaraciones = pintarFilas(
        "Declaraciones", "Son 5 por caso. Dos declaraciones del mismo tema con valores distintos son una contradicción.",
        { clase: "declaracion", nombres: ["Quién", "Tema", "Valor", "Texto"] }, declaraciones,
        function (f) { return [f.quien, f.tema, f.valor, f.texto]; });

      const error = el("p", "", "adm-aviso error", { role: "alert", hidden: "" });
      const guardar = el("button", edicion ? "Guardar cambios" : "Crear caso", "boton", { type: "button" });
      const cancelar = el("button", "Cancelar", "boton claro", { type: "button" });
      cancelar.addEventListener("click", function () { formulario.replaceChildren(); });

      function cuerpo() {
        const enf = enfermedades.map(function (f) {
          return { id: f.id || A.aAtomo(f.nombre.value), nombre: f.nombre.value.trim() };
        });
        return {
          nombre: nombre.value.trim(),
          motivo: motivo.value.trim(),
          paciente: {
            nombre: pNombre.value.trim(),
            edad: pEdad.value === "" ? null : Number(pEdad.value),
            peso_kg: pPeso.value === "" ? null : Number(pPeso.value),
            embarazo: pEmbarazo.value,
            alergias: listaDeAtomos(pAlergias.value),
            cronicas: listaDeAtomos(pCronicas.value),
            medicamentos_actuales: listaDeAtomos(pMeds.value),
          },
          enfermedades: enf,
          evidencias: evidencias.map(function (f) {
            return {
              id: f.id, tipo: f.tipo.value, tema: A.aAtomo(f.tema.value), valor: valorDe(f.valor.value),
              texto: f.texto.value.trim(), dia: f.dia.value === "" ? null : Number(f.dia.value),
            };
          }),
          antecedentes: antecedentes.map(function (f) {
            return { id: f.id, tema: A.aAtomo(f.tema.value), valor: valorDe(f.valor.value), texto: f.texto.value.trim() };
          }),
          declaraciones: declaraciones.map(function (f) {
            return { id: f.id, quien: f.quien.value, tema: A.aAtomo(f.tema.value), valor: valorDe(f.valor.value), texto: f.texto.value.trim() };
          }),
        };
      }

      guardar.addEventListener("click", async function () {
        error.hidden = true;
        const datos = cuerpo();
        const idFinal = edicion ? d.id : idCaso.value.trim();
        if (!edicion && !/^caso[0-9]{1,6}$/.test(idFinal)) {
          error.textContent = "El id del caso debe ser caso seguido de un número, por ejemplo caso4.";
          error.hidden = false;
          return;
        }
        guardar.disabled = true;
        try {
          if (edicion) await A.llamar(API + "/" + encodeURIComponent(d.id), "PUT", datos);
          else await A.llamar(API, "POST", Object.assign({ id: idFinal }, datos));
          formulario.replaceChildren();
          await cargar();
          decir(edicion ? "Cambios guardados. El avance de la consulta de este caso se reinició." : "Caso creado.");
        } catch (e) {
          error.textContent = e.message;
          error.hidden = false;
          guardar.disabled = false;
        }
      });

      const encabezado = el("div", undefined, "adm-rejilla");
      encabezado.append(
        campo("Id del caso", idCaso, edicion ? "El id no se puede cambiar." : "caso seguido de un número, por ejemplo caso4."),
        campo("Nombre del caso", nombre),
      );
      const gPaciente = grupo("Paciente");
      const rejillaP = el("div", undefined, "adm-rejilla");
      rejillaP.append(
        campo("Nombre", pNombre), campo("Embarazo", pEmbarazo),
        campo("Edad", pEdad), campo("Peso (kg)", pPeso),
        campo("Alergias", pAlergias, "Separadas por comas (penicilina, latex)."),
        campo("Enfermedades crónicas", pCronicas, "Separadas por comas."),
        campo("Medicamentos actuales", pMeds, "Separados por comas."),
      );
      gPaciente.appendChild(rejillaP);
      const pie = el("div", undefined, "adm-pie");
      pie.append(guardar, cancelar);
      const caja = el("section", undefined, "adm-caja");
      caja.append(
        el("h4", edicion ? "Editar " + d.nombre : "Nuevo caso"),
        encabezado, campo("Motivo de consulta", motivo, "Lo que el paciente cuenta al llegar."),
        gPaciente, gEnfermedades, gEvidencias, gAntecedentes, gDeclaraciones, error, pie,
      );
      formulario.replaceChildren(caja);
      (edicion ? nombre : idCaso).focus();
      caja.scrollIntoView({ block: "start", behavior: "smooth" });
    }

    nuevo.addEventListener("click", function () { abrirFormulario(null); });
    cargar();
  }

  iniciarCasos();
})();
