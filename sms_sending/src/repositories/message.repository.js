const AppError = require('../errors/app-error');
const { assertTransition } = require('../models/message.model');

const messages = new Map();

function clone(record) {
  return record ? { ...record } : null;
}

async function create(message) {
  if (messages.has(message.id)) {
    throw new AppError(`Message with id "${message.id}" already exists.`, {
      statusCode: 409,
      code: 'DUPLICATE_MESSAGE_ID',
    });
  }

  const record = clone(message);
  messages.set(record.id, record);
  return clone(record);
}

async function findById(id) {
  return clone(messages.get(id));
}

async function findAll({ status } = {}) {
  const results = Array.from(messages.values())
    .reverse()
    .filter((record) => (status ? record.status === status : true))
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  return results.map(clone);
}

async function findByStatus(status) {
  return findAll({ status });
}

async function update(id, updates = {}) {
  const existing = messages.get(id);
  if (!existing) {
    return null;
  }

  if (Object.prototype.hasOwnProperty.call(updates, 'status')) {
    throw new Error(
      'Use transitionStatus() instead of update() to change message status.'
    );
  }

  const { id: _ignoredId, createdAt: _ignoredCreatedAt, ...safeUpdates } = updates;

  const updated = {
    ...existing,
    ...safeUpdates,
    updatedAt: new Date().toISOString(),
  };

  messages.set(id, updated);
  return clone(updated);
}

async function transitionStatus(id, nextStatus, updates = {}) {
  const existing = messages.get(id);
  if (!existing) {
    return null;
  }

  assertTransition(existing.status, nextStatus);

  const {
    id: _ignoredId,
    createdAt: _ignoredCreatedAt,
    status: _ignoredStatus,
    ...safeUpdates
  } = updates;

  const updated = {
    ...existing,
    ...safeUpdates,
    status: nextStatus,
    updatedAt: new Date().toISOString(),
  };

  messages.set(id, updated);
  return clone(updated);
}

async function clear() {
  messages.clear();
}

module.exports = {
  create,
  findById,
  findAll,
  findByStatus,
  update,
  transitionStatus,
  clear,
};
