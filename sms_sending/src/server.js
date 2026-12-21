const app = require('./app');
const env = require('./config/env');
const logger = require('./utils/logger');

const server = app.listen(env.port, () => {
  logger.info('Server started', {
    service: env.serviceName,
    environment: env.nodeEnv,
    port: env.port,
  });
});

function shutdown(signal) {
  logger.info('Shutdown signal received', { signal });

  server.close((err) => {
    if (err) {
      logger.error('Error closing HTTP server', { error: err });
      process.exit(1);
    }

    logger.info('HTTP server closed gracefully');
    process.exit(0);
  });

  setTimeout(() => {
    logger.error('Forced shutdown after timeout');
    process.exit(1);
  }, 10000).unref();
}

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));

process.on('unhandledRejection', (reason) => {
  logger.error('Unhandled promise rejection', { error: reason });
  shutdown('unhandledRejection');
});

process.on('uncaughtException', (error) => {
  logger.error('Uncaught exception', { error });
  shutdown('uncaughtException');
});
