const auditLogs = [];

function clone(entry) {
  return {
    ...entry,
    metadata: { ...entry.metadata },
  };
}

async function append(entry) {
  const record = clone(entry);
  auditLogs.push(record);
  return clone(record);
}

async function findByMessageId(messageId) {
  return auditLogs
    .filter((entry) => entry.messageId === messageId)
    .map(clone);
}

async function findAll() {
  return auditLogs.map(clone);
}

async function clear() {
  auditLogs.length = 0;
}

module.exports = {
  append,
  findByMessageId,
  findAll,
  clear,
};
