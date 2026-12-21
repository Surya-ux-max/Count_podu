const dotenv = require('dotenv');

dotenv.config();

function parsePositiveInt(value, fallback, name) {
  if (value === undefined || value === '') {
    return fallback;
  }

  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    throw new Error(`Invalid environment variable ${name}: expected a positive integer, got "${value}"`);
  }

  return parsed;
}

const VALID_NODE_ENVS = ['development', 'test', 'production'];
const VALID_LOG_LEVELS = ['debug', 'info', 'warn', 'error'];

const nodeEnv = process.env.NODE_ENV || 'development';
if (!VALID_NODE_ENVS.includes(nodeEnv)) {
  throw new Error(`Invalid NODE_ENV "${nodeEnv}". Expected one of: ${VALID_NODE_ENVS.join(', ')}`);
}

const logLevel = (process.env.LOG_LEVEL || 'info').toLowerCase();
if (!VALID_LOG_LEVELS.includes(logLevel)) {
  throw new Error(`Invalid LOG_LEVEL "${logLevel}". Expected one of: ${VALID_LOG_LEVELS.join(', ')}`);
}

const rawCorsOrigin = process.env.CORS_ORIGIN || '*';
const corsOrigin =
  rawCorsOrigin === '*'
    ? '*'
    : rawCorsOrigin
        .split(',')
        .map((origin) => origin.trim())
        .filter(Boolean);

const env = Object.freeze({
  nodeEnv,
  isProduction: nodeEnv === 'production',
  isTest: nodeEnv === 'test',
  serviceName: process.env.SERVICE_NAME || 'sms-sending-api',
  port: parsePositiveInt(process.env.PORT, 3000, 'PORT'),
  logLevel,
  corsOrigin,
  rateLimit: Object.freeze({
    windowMs: parsePositiveInt(process.env.RATE_LIMIT_WINDOW_MS, 15 * 60 * 1000, 'RATE_LIMIT_WINDOW_MS'),
    max: parsePositiveInt(process.env.RATE_LIMIT_MAX, 100, 'RATE_LIMIT_MAX'),
  }),
  // DEVELOPMENT-ONLY auth credentials loaded from environment (blocked in production).
  devAuth: Object.freeze({
    senderId: process.env.DEV_SENDER_ID || 'sender-dev-1',
    senderToken: process.env.DEV_SENDER_TOKEN || '',
    reviewerId: process.env.DEV_REVIEWER_ID || 'reviewer-dev-1',
    reviewerToken: process.env.DEV_REVIEWER_TOKEN || '',
  }),
});

module.exports = env;
