import jwt from 'jsonwebtoken';
import { v4 as uuidv4 } from 'uuid';

export function signAccessToken(payload, options = {}) {
  const secret = process.env.ACCESS_TOKEN_SECRET;
  const expiresIn = process.env.ACCESS_TOKEN_TTL || '15m';
  if (!secret) throw new Error('ACCESS_TOKEN_SECRET not set');
  const token = jwt.sign(payload, secret, { expiresIn, ...options });
  const { exp } = jwt.decode(token);
  return { token, exp };
}

export function signRefreshToken(payload, options = {}) {
  const secret = process.env.REFRESH_TOKEN_SECRET;
  const expiresIn = process.env.REFRESH_TOKEN_TTL || '7d';
  if (!secret) throw new Error('REFRESH_TOKEN_SECRET not set');
  const jti = uuidv4();
  const token = jwt.sign({ ...payload, jti }, secret, { expiresIn, ...options });
  const { exp } = jwt.decode(token);
  return { token, exp, jti };
}

export function verifyAccessToken(token) {
  const secret = process.env.ACCESS_TOKEN_SECRET;
  if (!secret) throw new Error('ACCESS_TOKEN_SECRET not set');
  return jwt.verify(token, secret);
}

export function verifyRefreshToken(token) {
  const secret = process.env.REFRESH_TOKEN_SECRET;
  if (!secret) throw new Error('REFRESH_TOKEN_SECRET not set');
  return jwt.verify(token, secret);
}
