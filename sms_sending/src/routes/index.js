const express = require('express');
const healthRoutes = require('./health.routes');
const messageRoutes = require('./message.routes');

const router = express.Router();

router.use('/health', healthRoutes);
router.use('/messages', messageRoutes);

module.exports = router;
