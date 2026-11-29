const express = require('express');
const router = express.Router();
// TODO: limitar intentos de login por IP

router.post('/login', async (req, res) => {
  const { email, password } = req.body;
  const usuario = await req.app.locals.usuarios.verificar(email, password);
  if (!usuario) return res.status(401).json({ error: 'Credenciales inválidas' });
  req.session.usuarioId = usuario.id;
  res.json({ ok: true });
});

router.post('/logout', (req, res) => {
  req.session.destroy(() => res.json({ ok: true }));
});

module.exports = router;
