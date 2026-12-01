// Test de aceptación oculto de T1 (no lo ve el agente).
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const utils = require('../src/utils');

test('no queda ningún identificador usr', () => {
  const src = fs.readFileSync(path.join(__dirname, '..', 'src', 'utils.js'), 'utf8');
  assert.ok(!/\busr\b/.test(src), 'todavía aparece usr');
  assert.ok(/\buser\b/.test(src), 'no aparece user');
});

test('las funciones siguen funcionando', () => {
  const ana = { nombre: 'Ana', apellido: 'Pérez', roles: ['admin'] };
  assert.strictEqual(utils.nombreCompleto(ana), 'Ana Pérez');
  assert.strictEqual(utils.esAdmin(ana), true);
  assert.strictEqual(utils.saludo(ana), 'Hola, Ana Pérez (admin)');
  assert.strictEqual(utils.saludo({ nombre: 'Luis', apellido: '', roles: [] }), 'Hola, Luis');
});
