const express = require('express');
const messageController = require('../controllers/message.controller');
const validateRequest = require('../middleware/validation.middleware');
const {
  createMessageValidator,
  messageIdParamValidator,
  listMessagesValidator,
} = require('../validators/message.validator');

const router = express.Router();

router.post('/', createMessageValidator, validateRequest, messageController.createMessage);
router.get('/', listMessagesValidator, validateRequest, messageController.listMessages);
router.get('/:id', messageIdParamValidator, validateRequest, messageController.getMessageById);

module.exports = router;
