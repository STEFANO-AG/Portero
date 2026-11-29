const express = require('express');
const { middlewareSesion, requiereLogin } = require('./auth/sesiones');
const login = require('./auth/login');
const { manejarError } = require('./api/errores');

const app = express();
app.use(express.json());
app.use(middlewareSesion());
app.use('/auth', login);
app.get('/perfil', requiereLogin, (req, res) => res.json({ id: req.session.usuarioId }));
// TODO: añadir cabeceras de seguridad (helmet)
app.use(manejarError);

module.exports = app;
