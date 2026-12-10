/* Archivo farmacológico: catálogo de medicamentos de solo lectura, con buscador.
   Lee la misma lista que el administrador (GET /api/admin/medicamentos).
   Usa pedir() y crear() de app.js; todo el texto entra con textContent, nunca con innerHTML. */
(function () {
  "use strict";

  const lista = document.getElementById("cat-lista");
  const resumen = document.getElementById("cat-resumen");
  const buscador = document.getElementById("cat-buscar");

  let medicamentos = [];
  const enfermedades = {};   // id -> nombre
  const principios = {};     // id -> principio activo

  function normalizar(texto) {
    return texto.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  }

  // Los identificadores internos (hipertension_arterial) se muestran como texto normal.
  function legible(id) {
    return id.replace(/_/g, " ");
  }

  function nombreDe(id) {
    return enfermedades[id] || principios[id] || legible(id);
  }

  function unir(valores, vacio) {
    return valores.length ? valores.join(", ") : vacio;
  }

  function fila(rotulo, valor) {
    const grupo = crear("div");
    grupo.append(crear("dt", rotulo), crear("dd", valor));
    return grupo;
  }

  function tarjeta(m) {
    const t = crear("article", undefined, "tarjeta");
    t.appendChild(crear("h3", m.principio));
    t.appendChild(crear("span", m.id, "cat-id"));
    if (m.requiere_medico) t.appendChild(crear("span", "Requiere valoración médica", "cat-marca"));

    const datos = crear("dl", undefined, "datos");
    datos.append(
      fila("Indicaciones", unir(m.indicaciones, "Sin indicaciones registradas")),
      fila("Indicado para", unir(m.indicado_para.map(nombreDe), "Ninguna enfermedad en particular")),
      fila("Contraindicaciones", unir(m.contraindicaciones.map(nombreDe), "Ninguna registrada")),
      fila("Interacciones", unir(m.interacciones.map(nombreDe), "Ninguna relevante registrada")),
      fila("Dosis de referencia (adultos)", m.dosis)
    );
    if (m.alternativas.length) datos.appendChild(fila("Alternativas", unir(m.alternativas.map(nombreDe), "")));
    t.appendChild(datos);
    return t;
  }

  function textoBuscable(m) {
    return normalizar([m.principio, m.id].concat(m.indicaciones, m.indicado_para.map(nombreDe)).join(" "));
  }

  function pintar() {
    const consulta = normalizar(buscador.value.trim());
    const visibles = consulta
      ? medicamentos.filter(function (m) { return m.buscable.indexOf(consulta) >= 0; })
      : medicamentos;

    resumen.textContent = consulta
      ? visibles.length + " de " + medicamentos.length + " medicamentos"
      : medicamentos.length + (medicamentos.length === 1 ? " medicamento" : " medicamentos");

    lista.replaceChildren();
    if (!visibles.length) {
      lista.appendChild(crear("p", medicamentos.length
        ? "Ningún medicamento coincide con tu búsqueda."
        : "Todavía no hay medicamentos registrados.", "vacio"));
      return;
    }
    visibles.forEach(function (m) { lista.appendChild(tarjeta(m)); });
  }

  async function iniciar() {
    lista.replaceChildren(crear("p", "Cargando medicamentos...", "vacio"));
    try {
      const datos = await pedir("/api/admin/medicamentos");
      datos.enfermedades.forEach(function (e) { enfermedades[e.id] = e.nombre; });
      datos.medicamentos.forEach(function (m) { principios[m.id] = m.principio; });
      medicamentos = datos.medicamentos
        .slice()
        .sort(function (a, b) { return a.principio.localeCompare(b.principio, "es"); })
        .map(function (m) { return Object.assign({ buscable: textoBuscable(m) }, m); });
      pintar();
    } catch (error) {
      resumen.textContent = "";
      lista.replaceChildren(crear("p", error.message, "error"));
    }
  }

  buscador.addEventListener("input", pintar);
  iniciar();
})();
