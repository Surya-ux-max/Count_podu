const crypto = require('crypto');

const AUDIT_ACTION = Object.freeze({
  MESSAGE_CREATED: 'MESSAGE_CREATED',
  MESSAGE_APPROVED: 'MESSAGE_APPROVED',
  MESSAGE_REJECTED: 'MESSAGE_REJECTED',
  MESSAGE_SEND_STARTED: 'MESSAGE_SEND_STARTED',
  MESSAGE_SENT: 'MESSAGE_SENT',
  MESSAGE_SEND_FAILED: 'MESSAGE_SEND_FAILED',
  DELIVERY_STATUS_UPDATED: 'DELIVERY_STATUS_UPDATED',
});

function createAuditLog({
  messageId,
  action,
  actorId,
  actorRole,
  metadata = {},
}) {
  return {
    id: crypto.randomUUID(),
    messageId,
    action,
    actorId,
    actorRole,
    metadata: { ...metadata },
    timestamp: new Date().toISOString(),
  };
}

module.exports = {
  AUDIT_ACTION,
  createAuditLog,
};
