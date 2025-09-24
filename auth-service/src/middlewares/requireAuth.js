import createError from 'http-errors';
import { verifyAccessToken } from '../utils/jwt.js';

export default function requireAuth(req, _res, next) {
  try {
    const header = req.headers.authorization || '';
    const [, token] = header.split(' ');
    if (!token) return next(createError(401, 'Missing Authorization Bearer token'));
    const payload = verifyAccessToken(token);
    req.userId = payload.sub || payload.userId || payload.id; // support multiple claims
    if (!req.userId) return next(createError(401, 'Invalid token payload'));
    return next();
  } catch (err) {
    return next(createError(401, 'Invalid or expired access token'));
  }
}
