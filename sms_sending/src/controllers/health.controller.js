const env = require('../config/env');
const { sendSuccess } = require('../utils/api-response');

function getHealth(_req, res) {
  return sendSuccess(res, {
    message: 'Service is healthy',
    data: {
      status: 'UP',
      service: env.serviceName,
      environment: env.nodeEnv,
      uptimeSeconds: Math.floor(process.uptime()),
      timestamp: new Date().toISOString(),
    },
  });
}

module.exports = {
  getHealth,
};
