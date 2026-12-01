// =====================================================================
// Frontend del gestor de tareas: consume la API de FastAPI con fetch()
// =====================================================================

const API = "/api";
let ordenActual = "prioridad";
let editandoId = null; // id de la tarea que se está editando (null = modo agregar)

const COLOR = { alta: "#d64545", media: "#e09b1a", baja: "#3a9d5d" };
const $ = (sel) => document.querySelector(sel);

// ---------------------------------------------------------------------
// Utilidades
// ---------------------------------------------------------------------
async function api(ruta, opciones = {}) {
  const resp = await fetch(API + ruta, {
    headers: { "Content-Type": "application/json" },
    ...opciones,
  });
  if (resp.status === 204) return null;
  const datos = await resp.json().catch(() => null);
  if (!resp.ok) {
    let msg = datos?.detail ?? `Error ${resp.status}`;
    if (Array.isArray(msg)) msg = msg.map((d) => d.msg).join(". "); // errores de validación
    throw new Error(msg);
  }
  return datos;
}

function avisar(texto, esError = false) {
  const el = $("#aviso");
  el.textContent = texto;
  el.className = "aviso" + (esError ? " error-aviso" : "");
  clearTimeout(avisar.t);
  avisar.t = setTimeout(() => el.classList.add("oculto"), 3000);
}

function escapar(texto) {
  const div = document.createElement("div");
  div.textContent = texto;
  return div.innerHTML;
}

function hoyISO() {
  const d = new Date();
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 10);
}

function formatoFecha(iso) {
  const [a, m, d] = iso.split("-");
  const vencida = iso < hoyISO();
  return `<span class="${vencida ? "vencida" : ""}">${d}/${m}/${a}${vencida ? " (vencida)" : ""}</span>`;
}

const chip = (p) => `<span class="prio ${p}">${p}</span>`;

// ---------------------------------------------------------------------
// Render principal
// ---------------------------------------------------------------------
async function refrescar() {
  try {
    const [tareas, estado] = await Promise.all([
      api(`/tareas?orden=${ordenActual}`),
      api("/estructuras"),
    ]);
    pintarLista(tareas);
    await pintarPrioritaria();
    pintarAVL(estado.avl);
    pintarHeap(estado.heap);
    $("#contador").textContent = estado.total;
  } catch (e) {
    avisar("No se pudo conectar con la API: " + e.message, true);
  }
}

function pintarLista(tareas) {
  $("#lista").innerHTML = tareas
    .map(
      (t) => `
      <tr data-id="${t.id}">
        <td><b>${t.id}</b></td>
        <td>${escapar(t.descripcion)}</td>
        <td>${chip(t.prioridad)}</td>
        <td>${formatoFecha(t.fecha_vencimiento)}</td>
        <td class="acciones">
          <button class="mini secundario" data-accion="editar" data-id="${t.id}">Editar</button>
          <button class="mini" data-accion="completar" data-id="${t.id}">Completar</button>
        </td>
      </tr>`
    )
    .join("");
  $("#lista-vacia").classList.toggle("oculto", tareas.length > 0);
}

async function pintarPrioritaria() {
  const cont = $("#prioritaria");
  try {
    const t = await api("/tareas/prioritaria");
    cont.className = "";
    cont.innerHTML = `
      <div>${chip(t.prioridad)} &nbsp;ID ${t.id}</div>
      <div class="desc">${escapar(t.descripcion)}</div>
      <div>Vence: ${formatoFecha(t.fecha_vencimiento)}</div>`;
    $("#btn-completar-top").disabled = false;
  } catch {
    cont.className = "vacio";
    cont.textContent = "No hay tareas pendientes";
    $("#btn-completar-top").disabled = true;
  }
}

// ---------------------------------------------------------------------
// Dibujo de árboles en SVG
// nodo = { clave, color, info, izq, der }
// La posición x sale del orden inorden y la y de la profundidad.
// ---------------------------------------------------------------------
function dibujarArbol(svg, raiz) {
  svg.innerHTML = "";
  if (!raiz) {
    svg.setAttribute("width", 200);
    svg.setAttribute("height", 40);
    svg.innerHTML = `<text x="100" y="24" text-anchor="middle" fill="#6b7280" font-style="italic" font-size="13">(vacío)</text>`;
    return;
  }
  const SEP_X = 46, SEP_Y = 62, R = 17, MARGEN = 28;
  const nodos = [];
  let indice = 0, profMax = 0;

  (function recorrer(n, prof) {
    if (!n) return;
    recorrer(n.izq, prof + 1);
    n._x = MARGEN + indice++ * SEP_X;
    n._y = MARGEN + prof * SEP_Y;
    profMax = Math.max(profMax, prof);
    nodos.push(n);
    recorrer(n.der, prof + 1);
  })(raiz, 0);

  const ancho = MARGEN * 2 + (indice - 1) * SEP_X;
  const alto = MARGEN * 2 + profMax * SEP_Y + 10;
  svg.setAttribute("width", ancho);
  svg.setAttribute("height", alto);
  svg.setAttribute("viewBox", `0 0 ${ancho} ${alto}`);

  let aristas = "", circulos = "";
  for (const n of nodos) {
    for (const h of [n.izq, n.der]) {
      if (h) aristas += `<line class="arista" x1="${n._x}" y1="${n._y}" x2="${h._x}" y2="${h._y}"/>`;
    }
    circulos += `
      <g class="nodo">
        <circle cx="${n._x}" cy="${n._y}" r="${R}" fill="${n.color}"/>
        <text class="clave" x="${n._x}" y="${n._y}">${n.clave}</text>
        ${n.info !== undefined ? `<text class="info" x="${n._x}" y="${n._y + R + 12}">${n.info}</text>` : ""}
      </g>`;
  }
  svg.innerHTML = aristas + circulos;
}

function pintarAVL(avl) {
  const convertir = (n) =>
    n && {
      clave: n.clave,
      color: COLOR[n.valor.prioridad],
      info: n.balance > 0 ? `+${n.balance}` : n.balance,
      izq: convertir(n.izq),
      der: convertir(n.der),
    };
  dibujarArbol($("#svg-avl"), convertir(avl.arbol));
  $("#metricas-avl").innerHTML =
    `Altura: <b>${avl.altura}</b> · Rotaciones acumuladas: <b>${avl.rotaciones}</b> · ` +
    `Propiedad AVL: <b>${avl.valido ? "✔ cumple" : "✘ NO cumple"}</b>`;
}

function pintarHeap(heap) {
  const arr = heap.arreglo;
  $("#arreglo-heap").innerHTML = arr
    .map(
      (t, i) => `
      <div class="celda" title="Prioridad ${t.prioridad}">
        <div class="i">${i}</div>
        <div class="v" style="background:${COLOR[t.prioridad]}">${t.id}</div>
      </div>`
    )
    .join("");
  // El arreglo se convierte en árbol: hijos de i en 2i+1 y 2i+2
  const aArbol = (i) =>
    i < arr.length
      ? { clave: arr[i].id, color: COLOR[arr[i].prioridad], izq: aArbol(2 * i + 1), der: aArbol(2 * i + 2) }
      : null;
  dibujarArbol($("#svg-heap"), aArbol(0));
  $("#metricas-heap").innerHTML =
    `Elementos: <b>${arr.length}</b> · Propiedad de montículo: <b>${heap.valido ? "✔ cumple" : "✘ NO cumple"}</b>`;
}

// ---------------------------------------------------------------------
// Formulario agregar / editar
// ---------------------------------------------------------------------
function modoAgregar() {
  editandoId = null;
  $("#form-tarea").reset();
  $("#f-fecha").value = hoyISO();
  $("#f-id").disabled = false;
  $("#titulo-form").textContent = "Agregar tarea";
  $("#btn-guardar").textContent = "Agregar";
  $("#btn-cancelar").classList.add("oculto");
}

async function modoEditar(id) {
  const { tarea } = await api(`/tareas/${id}`);
  editandoId = id;
  $("#f-id").value = tarea.id;
  $("#f-id").disabled = true; // el id es la clave del AVL: no se cambia
  $("#f-desc").value = tarea.descripcion;
  $("#f-prio").value = tarea.prioridad;
  $("#f-fecha").value = tarea.fecha_vencimiento;
  $("#titulo-form").textContent = `Editar tarea ${id}`;
  $("#btn-guardar").textContent = "Guardar cambios";
  $("#btn-cancelar").classList.remove("oculto");
  $("#f-desc").focus();
}

$("#form-tarea").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const datos = {
    descripcion: $("#f-desc").value.trim(),
    prioridad: $("#f-prio").value,
    fecha_vencimiento: $("#f-fecha").value,
  };
  try {
    if (editandoId === null) {
      datos.id = Number($("#f-id").value);
      await api("/tareas", { method: "POST", body: JSON.stringify(datos) });
      avisar(`Tarea ${datos.id} agregada al heap y al AVL`);
    } else {
      await api(`/tareas/${editandoId}`, { method: "PATCH", body: JSON.stringify(datos) });
      avisar(`Tarea ${editandoId} actualizada`);
    }
    modoAgregar();
    refrescar();
  } catch (e) {
    avisar(e.message, true);
  }
});

$("#btn-cancelar").addEventListener("click", modoAgregar);

// ---------------------------------------------------------------------
// Acciones
// ---------------------------------------------------------------------
$("#lista").addEventListener("click", async (ev) => {
  const btn = ev.target.closest("button[data-accion]");
  if (!btn) return;
  const id = Number(btn.dataset.id);
  try {
    if (btn.dataset.accion === "completar") {
      const t = await api(`/tareas/${id}`, { method: "DELETE" });
      avisar(`✓ Completada: "${t.descripcion}"`);
      if (editandoId === id) modoAgregar();
      refrescar();
    } else {
      await modoEditar(id);
    }
  } catch (e) {
    avisar(e.message, true);
  }
});

$("#btn-completar-top").addEventListener("click", async () => {
  try {
    const t = await api("/tareas/prioritaria/completar", { method: "POST" });
    avisar(`✓ Completada: "${t.descripcion}"`);
    refrescar();
  } catch (e) {
    avisar(e.message, true);
  }
});

$("#form-buscar").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const id = Number($("#b-id").value);
  const caja = $("#resultado-busqueda");
  document.querySelectorAll("tr.resaltada").forEach((tr) => tr.classList.remove("resaltada"));
  try {
    const r = await api(`/tareas/${id}`);
    const t = r.tarea;
    caja.innerHTML = `
      <div class="ok">
        <b>ID ${t.id}</b> · ${chip(t.prioridad)}<br/>
        ${escapar(t.descripcion)}<br/>
        Vence: ${formatoFecha(t.fecha_vencimiento)}<br/>
        <small>Encontrada visitando <b>${r.comparaciones}</b> nodo(s) · altura del árbol: ${r.altura_arbol}</small>
      </div>`;
    document.querySelector(`tr[data-id="${id}"]`)?.classList.add("resaltada");
  } catch (e) {
    caja.innerHTML = `<div class="error">${escapar(e.message)}</div>`;
  }
});

document.querySelectorAll(".toggle button").forEach((btn) =>
  btn.addEventListener("click", () => {
    document.querySelectorAll(".toggle button").forEach((b) => b.classList.remove("activo"));
    btn.classList.add("activo");
    ordenActual = btn.dataset.orden;
    refrescar();
  })
);

$("#btn-demo").addEventListener("click", async () => {
  await api("/demo", { method: "POST" });
  modoAgregar();
  avisar("Tareas de ejemplo cargadas");
  refrescar();
});

$("#btn-reiniciar").addEventListener("click", async () => {
  await api("/reiniciar", { method: "POST" });
  modoAgregar();
  $("#resultado-busqueda").innerHTML = "";
  avisar("Sistema reiniciado");
  refrescar();
});

// ---------------------------------------------------------------------
modoAgregar();
refrescar();
