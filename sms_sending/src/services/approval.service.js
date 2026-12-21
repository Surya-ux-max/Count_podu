const AppError = require('../errors/app-error');
const logger = require('../utils/logger');
const { MESSAGE_STATUS } = require('../models/message.model');
const { AUDIT_ACTION, createAuditLog } = require('../models/audit-log.model');
const messageRepository = require('../repositories/message.repository');
const auditLogRepository = require('../repositories/audit-log.repository');

async function getPendingMessages() {
  return messageRepository.findByStatus(MESSAGE_STATUS.PENDING_APPROVAL);
}

async function approveMessage({ messageId, reviewer }) {
  const existing = await messageRepository.findById(messageId);
  if (!existing) {
    throw new AppError(`Message not found: ${messageId}`, {
      statusCode: 404,
      code: 'MESSAGE_NOT_FOUND',
    });
  }

  if (existing.createdBy && existing.createdBy === reviewer.id) {
    throw new AppError('A sender cannot approve their own message.', {
      statusCode: 403,
      code: 'SELF_APPROVAL_FORBIDDEN',
    });
  }

  const approvedAt = new Date().toISOString();
  const updated = await messageRepository.transitionStatus(
    messageId,
    MESSAGE_STATUS.APPROVED,
    {
      approvedBy: reviewer.id,
      approvedAt,
    }
  );

  await auditLogRepository.append(
    createAuditLog({
      messageId,
      action: AUDIT_ACTION.MESSAGE_APPROVED,
      actorId: reviewer.id,
      actorRole: reviewer.role,
    })
  );

  logger.info('Message approved by reviewer', {
    messageId,
    reviewerId: reviewer.id,
    status: updated.status,
  });

  return updated;
}

async function rejectMessage({ messageId, reviewer, reason }) {
  const existing = await messageRepository.findById(messageId);
  if (!existing) {
    throw new AppError(`Message not found: ${messageId}`, {
      statusCode: 404,
      code: 'MESSAGE_NOT_FOUND',
    });
  }

  const rejectedAt = new Date().toISOString();
  const updated = await messageRepository.transitionStatus(
    messageId,
    MESSAGE_STATUS.REJECTED,
    {
      rejectedBy: reviewer.id,
      rejectedAt,
      rejectionReason: reason,
    }
  );

  await auditLogRepository.append(
    createAuditLog({
      messageId,
      action: AUDIT_ACTION.MESSAGE_REJECTED,
      actorId: reviewer.id,
      actorRole: reviewer.role,
      metadata: { reason },
    })
  );

  logger.info('Message rejected by reviewer', {
    messageId,
    reviewerId: reviewer.id,
    status: updated.status,
  });

  return updated;
}

module.exports = {
  getPendingMessages,
  approveMessage,
  rejectMessage,
};
