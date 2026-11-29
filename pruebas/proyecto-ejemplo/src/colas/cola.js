// Cola de trabajos en memoria con varios workers concurrentes.
// TODO: persistir la cola para no perder trabajos al reiniciar.
const pendientes = [];
const enCurso = new Set();
let procesados = 0;

function encolar(trabajo) {
  pendientes.push({ ...trabajo, intentos: 0 });
}

async function siguiente() {
  if (pendientes.length === 0) return null;
  const trabajo = pendientes[0];
  await reservar(trabajo);           // E/S simulada (p. ej. bloqueo en Redis)
  pendientes.shift();
  enCurso.add(trabajo.id);
  return trabajo;
}

async function reservar(trabajo) {
  await new Promise((r) => setTimeout(r, Math.random() * 5));
}

async function completar(trabajo) {
  enCurso.delete(trabajo.id);
  procesados = procesados + 1;
}

function estado() {
  return { pendientes: pendientes.length, enCurso: enCurso.size, procesados };
}

module.exports = { encolar, siguiente, completar, estado };
