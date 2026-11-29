// Utilidades generales.
// TODO: mover formatearFecha a un módulo de fechas.

function nombreCompleto(usr) {
  return `${usr.nombre} ${usr.apellido}`.trim();
}

function esAdmin(usr) {
  return Array.isArray(usr.roles) && usr.roles.includes('admin');
}

function saludo(usr) {
  const nombre = nombreCompleto(usr);
  return esAdmin(usr) ? `Hola, ${nombre} (admin)` : `Hola, ${nombre}`;
}

function formatearFecha(d) {
  return d.toISOString().slice(0, 10);
}

module.exports = { nombreCompleto, esAdmin, saludo, formatearFecha };
