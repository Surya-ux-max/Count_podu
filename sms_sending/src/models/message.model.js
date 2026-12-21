const crypto = require('crypto');
const AppError = require('../errors/app-error');

const MESSAGE_STATUS = Object.freeze({
  DRAFT: 'DRAFT',
  PENDING_APPROVAL: 'PENDING_APPROVAL',
  APPROVED: 'APPROVED',
  REJECTED: 'REJECTED',
  SENDING: 'SENDING',
  SENT: 'SENT',
  FAILED: 'FAILED',
});

const ALLOWED_TRANSITIONS = Object.freeze({
  [MESSAGE_STATUS.DRAFT]: Object.freeze([MESSAGE_STATUS.PENDING_APPROVAL]),
  [MESSAGE_STATUS.PENDING_APPROVAL]: Object.freeze([
    MESSAGE_STATUS.APPROVED,
    MESSAGE_STATUS.REJECTED,
  ]),
  [MESSAGE_STATUS.APPROVED]: Object.freeze([MESSAGE_STATUS.SENDING]),
  [MESSAGE_STATUS.REJECTED]: Object.freeze([]),
  [MESSAGE_STATUS.SENDING]: Object.freeze([
    MESSAGE_STATUS.SENT,
    MESSAGE_STATUS.FAILED,
  ]),
  [MESSAGE_STATUS.SENT]: Object.freeze([]),
  [MESSAGE_STATUS.FAILED]: Object.freeze([]),
});

function isValidStatus(status) {
  return Object.values(MESSAGE_STATUS).includes(status);
}

function canTransition(fromStatus, toStatus) {
  const allowed = ALLOWED_TRANSITIONS[fromStatus];
  if (!allowed) {
    return false;
  }
  return allowed.includes(toStatus);
}

function assertTransition(fromStatus, toStatus) {
  if (!canTransition(fromStatus, toStatus)) {
    throw new AppError(
      `Cannot transition message from "${fromStatus}" to "${toStatus}".`,
      {
        statusCode: 409,
        code: 'INVALID_STATE_TRANSITION',
        details: {
          from: fromStatus,
          to: toStatus,
          allowed: ALLOWED_TRANSITIONS[fromStatus] || [],
        },
      }
    );
  }
}

function createMessage({
  to,
  body,
  createdBy = null,
  status = MESSAGE_STATUS.PENDING_APPROVAL,
}) {
  if (!isValidStatus(status)) {
    throw new AppError(`Invalid message status "${status}".`, {
      statusCode: 400,
      code: 'INVALID_STATUS',
    });
  }

  const now = new Date().toISOString();

  return {
    id: crypto.randomUUID(),
    to,
    body,
    status,
    createdBy,
    createdAt: now,
    updatedAt: now,
    approvedBy: null,
    approvedAt: null,
    rejectedBy: null,
    rejectedAt: null,
    rejectionReason: null,
    provider: null,
    providerMessageId: null,
    sentAt: null,
    failureReason: null,
    deliveryStatus: null,
  };
}

module.exports = {
  MESSAGE_STATUS,
  ALLOWED_TRANSITIONS,
  isValidStatus,
  canTransition,
  assertTransition,
  createMessage,
};
