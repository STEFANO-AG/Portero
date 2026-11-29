const cola = require('./cola');

async function arrancarWorker(nombre, manejador) {
  for (;;) {
    const trabajo = await cola.siguiente();
    if (!trabajo) break;
    try {
      await manejador(trabajo);
      await cola.completar(trabajo);
    } catch (err) {
      // TODO: reintentos con backoff exponencial
      console.error(`[${nombre}] fallo en ${trabajo.id}:`, err.message);
    }
  }
}

module.exports = { arrancarWorker };
