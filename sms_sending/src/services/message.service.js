const AppError = require('../errors/app-error');
const logger = require('../utils/logger');
const { MESSAGE_STATUS, createMessage: buildMessage } = require('../models/message.model');
const messageRepository = require('../repositories/message.repository');

async function createMessage({ to, body, createdBy = null }) {
  const message = buildMessage({
    to,
    body,
    createdBy,
    status: MESSAGE_STATUS.PENDING_APPROVAL,
  });

  const saved = await messageRepository.create(message);

  logger.info('Message created and queued for approval', {
    messageId: saved.id,
    status: saved.status,
    bodyLength: saved.body.length,
  });

  return saved;
}

async function getMessageById(id) {
  const message = await messageRepository.findById(id);

  if (!message) {
    throw new AppError(`Message not found: ${id}`, {
      statusCode: 404,
      code: 'MESSAGE_NOT_FOUND',
    });
  }

  return message;
}

async function listMessages({ status } = {}) {
  return messageRepository.findAll({ status });
}

module.exports = {
  createMessage,
  getMessageById,
  listMessages,
};
