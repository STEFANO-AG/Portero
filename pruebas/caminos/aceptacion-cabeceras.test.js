// Test de aceptación de los caminos A y D: cada .js de src/ empieza con la cabecera pedida.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

function archivos(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? archivos(path.join(dir, e.name)) : e.name.endsWith('.js') ? [path.join(dir, e.name)] : []);
}

test('todos los .js de src/ tienen la cabecera', () => {
  const src = path.join(__dirname, '..', 'src');
  const lista = archivos(src);
  assert.ok(lista.length >= 9, `solo hay ${lista.length} archivos`);
  for (const f of lista) {
    const rel = path.relative(path.join(__dirname, '..'), f).split(path.sep).join('/');
    const primera = fs.readFileSync(f, 'utf8').split('\n')[0];
    assert.strictEqual(primera, `// Proyecto de ejemplo: ${rel}`, rel);
  }
});
