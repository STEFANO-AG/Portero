const test = require('node:test');
const assert = require('node:assert');
const { validarRegistro } = require('../src/registro/formulario');

test('exige nombre, email y contraseña', () => {
  const errores = validarRegistro({});
  assert.deepStrictEqual(errores.map((e) => e.campo), ['nombre', 'email', 'password']);
});

test('acepta datos válidos', () => {
  assert.deepStrictEqual(validarRegistro({ nombre: 'Ana', email: 'ana@ejemplo.com', password: '12345678' }), []);
});
