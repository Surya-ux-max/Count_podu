const express = require('express');
const messageController = require('../controllers/message.controller');
const validateRequest = require('../middleware/validation.middleware');
const { ROLES, authenticate, authorizeRoles } = require('../middleware/auth.middleware');
const {
  createMessageValidator,
  messageIdParamValidator,
  listMessagesValidator,
  rejectMessageValidator,
} = require('../validators/message.validator');

const router = express.Router();

router.use(authenticate);

router.post(
  '/',
  authorizeRoles(ROLES.SENDER),
  createMessageValidator,
  validateRequest,
  messageController.createMessage
);

router.get(
  '/',
  authorizeRoles(ROLES.SENDER, ROLES.REVIEWER),
  listMessagesValidator,
  validateRequest,
  messageController.listMessages
);

// Registered before /:id so "pending" is never captured as a message UUID.
router.get(
  '/pending',
  authorizeRoles(ROLES.REVIEWER),
  messageController.getPendingMessages
);

router.get(
  '/:id',
  authorizeRoles(ROLES.SENDER, ROLES.REVIEWER),
  messageIdParamValidator,
  validateRequest,
  messageController.getMessageById
);

router.post(
  '/:id/approve',
  authorizeRoles(ROLES.REVIEWER),
  messageIdParamValidator,
  validateRequest,
  messageController.approveMessage
);

router.post(
  '/:id/reject',
  authorizeRoles(ROLES.REVIEWER),
  messageIdParamValidator,
  rejectMessageValidator,
  validateRequest,
  messageController.rejectMessage
);

module.exports = router;
