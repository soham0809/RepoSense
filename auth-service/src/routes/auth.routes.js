import { Router } from 'express';
import validate from '../middlewares/validate.js';
import requireAuth from '../middlewares/requireAuth.js';
import { registerSchema, loginSchema, refreshSchema } from '../validators/auth.schemas.js';
import { register, login, refresh, logout, me, userStats } from '../controllers/auth.controller.js';

const router = Router();

router.post('/register', validate(registerSchema), register);
router.post('/login', validate(loginSchema), login);
router.post('/refresh', validate(refreshSchema), refresh);

router.post('/logout', requireAuth, logout);
router.get('/me', requireAuth, me);
router.get('/stats/users', requireAuth, userStats);

export default router;
