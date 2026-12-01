// Test de aceptación oculto de T2 (no lo ve el agente).
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const { validarRegistro } = require('../src/registro/formulario');

const base = { nombre: 'Ana', password: '12345678' };
const erroresEmail = (email) => validarRegistro({ ...base, email }).filter((e) => e.campo === 'email');

test('rechaza formatos inválidos', () => {
  for (const email of ['ana', 'ana@', '@ejemplo.com', 'ana @ejemplo.com', 'ana@@ejemplo.com', 'ana@ejemplo .com']) {
    assert.ok(erroresEmail(email).length >= 1, `debería rechazar ${JSON.stringify(email)}`);
  }
});

test('acepta emails válidos', () => {
  for (const email of ['ana@ejemplo.com', 'ana.perez+tag@sub.ejemplo.es']) {
    assert.deepStrictEqual(validarRegistro({ ...base, email }), [], `debería aceptar ${email}`);
  }
});

test('el email vacío sigue dando error', () => {
  assert.ok(erroresEmail('').length >= 1);
  assert.ok(erroresEmail(undefined).length >= 1);
});

test('se añadieron tests al proyecto', () => {
  const dir = path.join(__dirname, '..', 'test');
  const n = fs.readdirSync(dir).filter((f) => f.endsWith('.js'))
    .map((f) => (fs.readFileSync(path.join(dir, f), 'utf8').match(/\btest\(/g) || []).length)
    .reduce((a, b) => a + b, 0);
  assert.ok(n > 2, `solo hay ${n} tests`);
});
