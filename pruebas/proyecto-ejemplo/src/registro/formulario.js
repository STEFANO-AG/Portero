// Validación del formulario de registro.
const usuarios = require('./repositorio');

function validarRegistro(datos) {
  const errores = [];
  if (!datos.nombre || datos.nombre.trim().length < 2) {
    errores.push({ campo: 'nombre', mensaje: 'El nombre es obligatorio' });
  }
  // TODO: validar el formato del email
  if (!datos.email) {
    errores.push({ campo: 'email', mensaje: 'El email es obligatorio' });
  }
  if (!datos.password || datos.password.length < 8) {
    errores.push({ campo: 'password', mensaje: 'La contraseña debe tener al menos 8 caracteres' });
  }
  return errores;
}

async function registrar(datos) {
  const errores = validarRegistro(datos);
  if (errores.length) return { ok: false, errores };
  const usuario = await usuarios.crear(datos);
  return { ok: true, id: usuario.id };
}

module.exports = { validarRegistro, registrar };
