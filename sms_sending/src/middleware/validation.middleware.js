const { validationResult } = require('express-validator');
const AppError = require('../errors/app-error');

function validateRequest(req, _res, next) {
  const result = validationResult(req);

  if (!result.isEmpty()) {
    const details = result.array({ onlyFirstError: true }).map((err) => ({
      field: err.path,
      location: err.location,
      message: err.msg,
    }));

    return next(
      new AppError('Request validation failed.', {
        statusCode: 400,
        code: 'VALIDATION_ERROR',
        details,
      })
    );
  }

  return next();
}

module.exports = validateRequest;
