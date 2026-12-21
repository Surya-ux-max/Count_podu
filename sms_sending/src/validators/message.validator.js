const { body, param, query } = require('express-validator');
const { MESSAGE_STATUS } = require('../models/message.model');

const E164_PHONE_REGEX = /^\+[1-9]\d{6,14}$/;
const MAX_SMS_BODY_LENGTH = 1600;
const MIN_REJECTION_REASON_LENGTH = 3;
const MAX_REJECTION_REASON_LENGTH = 500;
const VALID_STATUSES = Object.values(MESSAGE_STATUS);

const createMessageValidator = [
  body('to')
    .exists({ values: 'null' })
    .withMessage('Recipient phone number (to) is required.')
    .bail()
    .isString()
    .withMessage('Recipient phone number (to) must be a string.')
    .bail()
    .trim()
    .notEmpty()
    .withMessage('Recipient phone number (to) cannot be empty.')
    .bail()
    .matches(E164_PHONE_REGEX)
    .withMessage('Recipient phone number (to) must be in E.164 format (e.g. +919876543210).'),

  body('body')
    .exists({ values: 'null' })
    .withMessage('Message body is required.')
    .bail()
    .isString()
    .withMessage('Message body must be a string.')
    .bail()
    .trim()
    .isLength({ min: 1, max: MAX_SMS_BODY_LENGTH })
    .withMessage(`Message body must be between 1 and ${MAX_SMS_BODY_LENGTH} characters.`),
];

const messageIdParamValidator = [
  param('id')
    .isUUID(4)
    .withMessage('Message id must be a valid UUID v4.'),
];

const listMessagesValidator = [
  query('status')
    .optional()
    .isIn(VALID_STATUSES)
    .withMessage(`status must be one of: ${VALID_STATUSES.join(', ')}.`),
];

const rejectMessageValidator = [
  body('reason')
    .exists({ values: 'null' })
    .withMessage('Rejection reason is required.')
    .bail()
    .isString()
    .withMessage('Rejection reason must be a string.')
    .bail()
    .trim()
    .isLength({ min: MIN_REJECTION_REASON_LENGTH, max: MAX_REJECTION_REASON_LENGTH })
    .withMessage(
      `Rejection reason must be between ${MIN_REJECTION_REASON_LENGTH} and ${MAX_REJECTION_REASON_LENGTH} characters.`
    ),
];

module.exports = {
  E164_PHONE_REGEX,
  MAX_SMS_BODY_LENGTH,
  createMessageValidator,
  messageIdParamValidator,
  listMessagesValidator,
  rejectMessageValidator,
};
