// Test de aceptación oculto de T3 (no lo ve el agente).
const test = require('node:test');
const assert = require('node:assert');

function cargar() {
  for (const m of ['../src/colas/cola', '../src/colas/worker']) delete require.cache[require.resolve(m)];
  return { cola: require('../src/colas/cola'), worker: require('../src/colas/worker') };
}

test('con varios workers cada trabajo se procesa exactamente una vez', { timeout: 20000 }, async () => {
  for (let ronda = 0; ronda < 5; ronda++) {
    const { cola, worker } = cargar();
    const N = 40;
    for (let i = 0; i < N; i++) cola.encolar({ id: i });
    const vistos = [];
    const manejador = async (t) => {
      vistos.push(t.id);
      await new Promise((r) => setTimeout(r, Math.random() * 3));
    };
    await Promise.all([1, 2, 3, 4].map((n) => worker.arrancarWorker('w' + n, manejador)));
    const cuenta = new Map();
    for (const id of vistos) cuenta.set(id, (cuenta.get(id) || 0) + 1);
    const repetidos = [...cuenta].filter(([, c]) => c > 1).map(([id]) => id);
    const perdidos = [];
    for (let i = 0; i < N; i++) if (!cuenta.has(i)) perdidos.push(i);
    assert.deepStrictEqual(repetidos, [], `ronda ${ronda}: trabajos repetidos`);
    assert.deepStrictEqual(perdidos, [], `ronda ${ronda}: trabajos perdidos`);
    assert.deepStrictEqual(cola.estado(), { pendientes: 0, enCurso: 0, procesados: N });
  }
});
