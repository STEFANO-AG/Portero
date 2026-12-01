// Test de aceptación oculto de T4 (no lo ve el agente).
const test = require('node:test');
const assert = require('node:assert');

function cargar() {
  for (const m of ['../src/colas/cola', '../src/colas/worker']) delete require.cache[require.resolve(m)];
  return { cola: require('../src/colas/cola'), worker: require('../src/colas/worker') };
}
const ids = (lista) => lista.map((x) => (x && x.id !== undefined ? x.id : x && x.trabajo && x.trabajo.id));

test('reintenta y termina bien al tercer intento', { timeout: 5000 }, async () => {
  const { cola, worker } = cargar();
  cola.encolar({ id: 'A' });
  let llamadas = 0;
  await worker.arrancarWorker('w', async () => {
    llamadas++;
    if (llamadas < 3) throw new Error('fallo temporal');
  });
  assert.strictEqual(llamadas, 3);
  assert.deepStrictEqual(ids(cola.fallidos()), []);
  assert.strictEqual(cola.estado().procesados, 1);
  assert.strictEqual(cola.estado().enCurso, 0);
});

test('tras 3 fallos va a fallidos y sigue con el resto', { timeout: 5000 }, async () => {
  const { cola, worker } = cargar();
  cola.encolar({ id: 'B' });
  cola.encolar({ id: 'C' });
  const llamadas = {};
  await worker.arrancarWorker('w', async (t) => {
    llamadas[t.id] = (llamadas[t.id] || 0) + 1;
    if (t.id === 'B') throw new Error('siempre falla');
  });
  assert.strictEqual(llamadas.B, 3);
  assert.strictEqual(llamadas.C, 1);
  assert.deepStrictEqual(ids(cola.fallidos()), ['B']);
  assert.strictEqual(cola.estado().procesados, 1);
  assert.strictEqual(cola.estado().enCurso, 0);
});

test('espera exponencial entre intentos (10 ms y 20 ms)', { timeout: 5000 }, async () => {
  const { cola, worker } = cargar();
  cola.encolar({ id: 'D' });
  const t0 = Date.now();
  await worker.arrancarWorker('w', async () => { throw new Error('x'); });
  assert.ok(Date.now() - t0 >= 25, `solo esperó ${Date.now() - t0} ms`);
});
