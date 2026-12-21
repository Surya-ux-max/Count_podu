const AppError = require('../errors/app-error');
const logger = require('../utils/logger');
const { MESSAGE_STATUS, createMessage: buildMessage } = require('../models/message.model');
const { AUDIT_ACTION, createAuditLog } = require('../models/audit-log.model');
const messageRepository = require('../repositories/message.repository');
const auditLogRepository = require('../repositories/audit-log.repository');

async function createMessage({ to, body, actor }) {
  const message = buildMessage({
    to,
    body,
    createdBy: actor ? actor.id : null,
    status: MESSAGE_STATUS.PENDING_APPROVAL,
  });

  const saved = await messageRepository.create(message);

  await auditLogRepository.append(
    createAuditLog({
      messageId: saved.id,
      action: AUDIT_ACTION.MESSAGE_CREATED,
      actorId: actor ? actor.id : 'anonymous',
      actorRole: actor ? actor.role : 'unknown',
    })
  );

  logger.info('Message created and queued for approval', {
    messageId: saved.id,
    status: saved.status,
    actorId: actor ? actor.id : null,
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

  const auditTrail = await auditLogRepository.findByMessageId(id);

  return {
    ...message,
    auditTrail,
  };
}

async function listMessages({ status } = {}) {
  return messageRepository.findAll({ status });
}

module.exports = {
  createMessage,
  getMessageById,
  listMessages,
};
