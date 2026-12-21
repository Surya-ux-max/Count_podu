const crypto = require('crypto');
const env = require('../config/env');
const AppError = require('../errors/app-error');

const ROLES = Object.freeze({
  SENDER: 'sender',
  REVIEWER: 'reviewer',
});

function safeEqual(provided, expected) {
  if (!provided || !expected) {
    return false;
  }

  const providedBuffer = Buffer.from(provided);
  const expectedBuffer = Buffer.from(expected);

  if (providedBuffer.length !== expectedBuffer.length) {
    return false;
  }

  return crypto.timingSafeEqual(providedBuffer, expectedBuffer);
}

function getDevAccounts() {
  return [
    {
      id: env.devAuth.senderId,
      role: ROLES.SENDER,
      token: env.devAuth.senderToken,
    },
    {
      id: env.devAuth.reviewerId,
      role: ROLES.REVIEWER,
      token: env.devAuth.reviewerToken,
    },
  ];
}

// DEVELOPMENT-ONLY authentication middleware using Bearer tokens from .env.
// Replace with JWT / OAuth2 / SSO before deploying to production.
function authenticate(req, _res, next) {
  if (env.isProduction) {
    return next(
      new AppError('Development authentication is disabled in production.', {
        statusCode: 503,
        code: 'AUTH_NOT_CONFIGURED',
      })
    );
  }

  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return next(
      new AppError('Missing or malformed Authorization header. Expected: Bearer <token>.', {
        statusCode: 401,
        code: 'UNAUTHORIZED',
      })
    );
  }

  const token = authHeader.slice('Bearer '.length).trim();
  if (!token) {
    return next(
      new AppError('Authentication token is required.', {
        statusCode: 401,
        code: 'UNAUTHORIZED',
      })
    );
  }

  const matchedAccount = getDevAccounts().find((account) =>
    safeEqual(token, account.token)
  );

  if (!matchedAccount) {
    return next(
      new AppError('Invalid authentication token.', {
        statusCode: 401,
        code: 'INVALID_TOKEN',
      })
    );
  }

  req.user = {
    id: matchedAccount.id,
    role: matchedAccount.role,
  };

  return next();
}

function authorizeRoles(...allowedRoles) {
  return (req, _res, next) => {
    if (!req.user) {
      return next(
        new AppError('Authentication required.', {
          statusCode: 401,
          code: 'UNAUTHORIZED',
        })
      );
    }

    if (!allowedRoles.includes(req.user.role)) {
      return next(
        new AppError('You do not have permission to perform this action.', {
          statusCode: 403,
          code: 'FORBIDDEN',
        })
      );
    }

    return next();
  };
}

module.exports = {
  ROLES,
  authenticate,
  authorizeRoles,
};
