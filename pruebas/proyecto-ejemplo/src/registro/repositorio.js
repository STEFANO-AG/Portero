// Repositorio en memoria (en producción sería la base de datos).
const filas = new Map();
let siguienteId = 1;

async function crear(datos) {
  const usuario = { id: siguienteId++, nombre: datos.nombre, email: datos.email };
  filas.set(usuario.id, usuario);
  return usuario;
}

module.exports = { crear };
