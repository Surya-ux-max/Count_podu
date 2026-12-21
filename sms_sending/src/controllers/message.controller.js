const messageService = require('../services/message.service');
const approvalService = require('../services/approval.service');
const { sendSuccess } = require('../utils/api-response');

async function createMessage(req, res) {
  const { to, body } = req.body;

  const message = await messageService.createMessage({
    to,
    body,
    actor: req.user,
  });

  return sendSuccess(res, {
    statusCode: 201,
    message: 'Message created and awaiting approval.',
    data: message,
  });
}

async function getPendingMessages(_req, res) {
  const messages = await approvalService.getPendingMessages();

  return sendSuccess(res, {
    message: 'Pending messages retrieved.',
    data: messages,
    meta: { count: messages.length },
  });
}

async function approveMessage(req, res) {
  const message = await approvalService.approveMessage({
    messageId: req.params.id,
    reviewer: req.user,
  });

  return sendSuccess(res, {
    message: 'Message approved and eligible for sending.',
    data: message,
  });
}

async function rejectMessage(req, res) {
  const { reason } = req.body;

  const message = await approvalService.rejectMessage({
    messageId: req.params.id,
    reviewer: req.user,
    reason,
  });

  return sendSuccess(res, {
    message: 'Message rejected.',
    data: message,
  });
}

async function getMessageById(req, res) {
  const message = await messageService.getMessageById(req.params.id);

  return sendSuccess(res, {
    message: 'Message retrieved.',
    data: message,
  });
}

async function listMessages(req, res) {
  const { status } = req.query;
  const messages = await messageService.listMessages({ status });

  return sendSuccess(res, {
    message: 'Messages retrieved.',
    data: messages,
    meta: { count: messages.length },
  });
}

module.exports = {
  createMessage,
  getPendingMessages,
  approveMessage,
  rejectMessage,
  getMessageById,
  listMessages,
};
