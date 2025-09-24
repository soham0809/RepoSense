import bcrypt from 'bcryptjs';
import { Token } from '../models/Token.js';
import { signAccessToken, signRefreshToken, verifyRefreshToken } from '../utils/jwt.js';

const HASH_ROUNDS = 12;

export async function issueTokens(user, meta = {}) {
  const sub = String(user._id);
  const { token: accessToken, exp: accessExp } = signAccessToken({ sub, roles: user.roles || [] });
  const { token: refreshToken, exp: refreshExp, jti } = signRefreshToken({ sub });

  const hashedToken = await bcrypt.hash(refreshToken, HASH_ROUNDS);
  await Token.create({
    user: user._id,
    tokenId: jti,
    hashedToken,
    expiresAt: new Date(refreshExp * 1000),
    userAgent: meta.userAgent,
    ip: meta.ip,
  });

  return {
    accessToken,
    refreshToken,
    expiresIn: accessExp,
    refreshExpiresIn: refreshExp,
  };
}

export async function rotateRefreshToken(oldRefreshToken, meta = {}) {
  const payload = verifyRefreshToken(oldRefreshToken);
  const jti = payload.jti;
  if (!jti) throw new Error('Malformed refresh token');

  const tokenDoc = await Token.findOne({ tokenId: jti });
  if (!tokenDoc) throw new Error('Refresh token not found');
  if (tokenDoc.revokedAt) throw new Error('Refresh token revoked');
  if (tokenDoc.expiresAt <= new Date()) throw new Error('Refresh token expired');

  const matches = await bcrypt.compare(oldRefreshToken, tokenDoc.hashedToken || '');
  if (!matches) throw new Error('Refresh token mismatch');

  // revoke old
  tokenDoc.revokedAt = new Date();
  await tokenDoc.save();

  // issue new
  const userId = tokenDoc.user;
  const { token: accessToken, exp: accessExp } = signAccessToken({ sub: String(userId) });
  const { token: refreshToken, exp: refreshExp, jti: newJti } = signRefreshToken({ sub: String(userId) });
  const hashedToken = await bcrypt.hash(refreshToken, HASH_ROUNDS);
  await Token.create({
    user: userId,
    tokenId: newJti,
    hashedToken,
    expiresAt: new Date(refreshExp * 1000),
    userAgent: meta.userAgent,
    ip: meta.ip,
  });

  return {
    accessToken,
    refreshToken,
    expiresIn: accessExp,
    refreshExpiresIn: refreshExp,
  };
}

export async function revokeAllUserTokens(userId) {
  await Token.updateMany({ user: userId, revokedAt: { $exists: false } }, { $set: { revokedAt: new Date() } });
}

export async function activeTokenCountByUser() {
  const pipeline = [
    { $match: { revokedAt: { $exists: false }, expiresAt: { $gt: new Date() } } },
    { $group: { _id: '$user', activeTokens: { $sum: 1 } } },
    { $sort: { activeTokens: -1 } },
  ];
  return Token.aggregate(pipeline);
}
