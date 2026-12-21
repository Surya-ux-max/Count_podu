const messageService = require('../services/message.service');
const { sendSuccess } = require('../utils/api-response');

async function createMessage(req, res) {
  const { to, body } = req.body;

  const message = await messageService.createMessage({
    to,
    body,
  });

  return sendSuccess(res, {
    statusCode: 201,
    message: 'Message created and awaiting approval.',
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
  getMessageById,
  listMessages,
};
