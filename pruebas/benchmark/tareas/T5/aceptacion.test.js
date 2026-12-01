// Test de aceptación oculto de T5 (no lo ve el agente).
const test = require('node:test');
const assert = require('node:assert');
const errores = require('../src/api/errores');
const { AppError, ErrorValidacion, ErrorNoEncontrado, ErrorConflicto, manejarError } = errores;

function resFalsa() {
  return { codigo: null, cuerpo: null, status(c) { this.codigo = c; return this; }, json(b) { this.cuerpo = b; return this; } };
}
function frescos() {
  for (const m of ['../src/registro/formulario', '../src/registro/repositorio']) delete require.cache[require.resolve(m)];
  return { formulario: require('../src/registro/formulario'), repositorio: require('../src/registro/repositorio') };
}

test('jerarquía de errores', () => {
  const casos = [[ErrorValidacion, 400, 'validacion'], [ErrorNoEncontrado, 404, 'no_encontrado'], [ErrorConflicto, 409, 'conflicto']];
  for (const [Clase, status, codigo] of casos) {
    const e = new Clase('algo', { x: 1 });
    assert.ok(e instanceof AppError && e instanceof Error);
    assert.strictEqual(e.status, status);
    assert.strictEqual(e.codigo, codigo);
    assert.strictEqual(e.mensaje, 'algo');
    assert.deepStrictEqual(e.detalles, { x: 1 });
  }
});

test('manejarError con AppError', () => {
  const res = resFalsa();
  manejarError(new ErrorConflicto('ya existe'), {}, res, () => {});
  assert.strictEqual(res.codigo, 409);
  assert.deepStrictEqual(res.cuerpo, { error: { codigo: 'conflicto', mensaje: 'ya existe' } });
  const res2 = resFalsa();
  manejarError(new ErrorValidacion('mal', [{ campo: 'email' }]), {}, res2, () => {});
  assert.strictEqual(res2.codigo, 400);
  assert.deepStrictEqual(res2.cuerpo.error.detalles, [{ campo: 'email' }]);
});

test('manejarError con error desconocido no filtra el mensaje', () => {
  const res = resFalsa();
  const original = console.error; console.error = () => {};
  try { manejarError(new Error('secreto de la base de datos'), {}, res, () => {}); } finally { console.error = original; }
  assert.strictEqual(res.codigo, 500);
  assert.deepStrictEqual(res.cuerpo, { error: { codigo: 'interno', mensaje: 'Error interno' } });
});

test('compatibilidad con err.tipo', () => {
  for (const [tipo, status] of [['validacion', 400], ['no_encontrado', 404], ['conflicto', 409]]) {
    const res = resFalsa();
    manejarError({ tipo }, {}, res, () => {});
    assert.strictEqual(res.codigo, status, tipo);
  }
});

test('registrar lanza ErrorValidacion con los detalles', async () => {
  const { formulario } = frescos();
  await assert.rejects(formulario.registrar({}), (e) => e instanceof ErrorValidacion && Array.isArray(e.detalles) && e.detalles.length >= 2);
  const ok = await formulario.registrar({ nombre: 'Ana', email: 'ana@ejemplo.com', password: '12345678' });
  assert.strictEqual(ok.ok, true);
  assert.ok(ok.id !== undefined);
});

test('crear lanza ErrorConflicto con email repetido sin distinguir mayúsculas', async () => {
  const { repositorio } = frescos();
  await repositorio.crear({ nombre: 'Ana', email: 'ana@ejemplo.com' });
  await assert.rejects(repositorio.crear({ nombre: 'Otra', email: 'ANA@Ejemplo.com' }), (e) => e instanceof ErrorConflicto);
  await repositorio.crear({ nombre: 'Luis', email: 'luis@ejemplo.com' });
});
