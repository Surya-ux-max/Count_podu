const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const env = require('./config/env');
const logger = require('./utils/logger');
const apiRoutes = require('./routes');
const requestLogger = require('./middleware/request-logger.middleware');
const { apiLimiter } = require('./middleware/rate-limit.middleware');
const { notFoundHandler, errorHandler } = require('./middleware/error.middleware');

logger.setLevel(env.logLevel);

const app = express();

app.disable('x-powered-by');
app.use(helmet());
app.use(cors({ origin: env.corsOrigin }));
app.use(requestLogger);
app.use(express.json({ limit: '16kb' }));

app.use('/api', apiLimiter, apiRoutes);

app.use(notFoundHandler);
app.use(errorHandler);

module.exports = app;
