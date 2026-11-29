// Manejo de errores de la API.
function manejarError(err, req, res, next) {
  if (err.tipo === 'validacion') return res.status(400).json({ error: 'Bad request' });
  if (err.tipo === 'no_encontrado') return res.status(404).json({ error: 'Not found' });
  if (err.tipo === 'conflicto') return res.status(409).json({ error: 'Error' });
  console.error(err);
  res.status(500).json({ error: 'Internal error' });
}

module.exports = { manejarError };
