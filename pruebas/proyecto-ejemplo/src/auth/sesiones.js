// Autenticación basada en sesiones de servidor (express-session).
const session = require('express-session');

function middlewareSesion() {
  return session({
    secret: process.env.SESSION_SECRET || 'cambiar-esto',
    resave: false,
    saveUninitialized: false,
    cookie: { httpOnly: true, maxAge: 1000 * 60 * 60 * 8 },
  });
}

function requiereLogin(req, res, next) {
  if (!req.session || !req.session.usuarioId) {
    return res.status(401).json({ error: 'No autorizado' });
  }
  next();
}

module.exports = { middlewareSesion, requiereLogin };
