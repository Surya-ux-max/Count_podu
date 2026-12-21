const { rateLimit } = require('express-rate-limit');
const env = require('../config/env');
const { sendError } = require('../utils/api-response');

const apiLimiter = rateLimit({
  windowMs: env.rateLimit.windowMs,
  limit: env.rateLimit.max,
  standardHeaders: true,
  legacyHeaders: false,
  handler: (_req, res) => {
    sendError(res, {
      statusCode: 429,
      code: 'RATE_LIMIT_EXCEEDED',
      message: 'Too many requests. Please try again later.',
    });
  },
});

module.exports = {
  apiLimiter,
};
