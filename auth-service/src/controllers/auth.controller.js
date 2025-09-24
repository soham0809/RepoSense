import { User } from '../models/User.js';
import { hashPassword, verifyPassword } from '../utils/password.js';
import { issueTokens, rotateRefreshToken, revokeAllUserTokens, activeTokenCountByUser } from '../services/token.service.js';
import { ApiResponse, ApiError, asyncHandler } from '../../../shared/utils/api-response.js';
import Logger from '../../../shared/utils/logger.js';

export const register = asyncHandler(async (req, res) => {
  const { email, password, name } = req.body;
  
  Logger.info(`Registration attempt for email: ${email}`);
  
  const existing = await User.findOne({ email });
  if (existing) {
    throw ApiError.conflict('Email already registered');
  }
  
  const passwordHash = await hashPassword(password);
  const user = await User.create({ email, passwordHash, name });
  
  const tokens = await issueTokens(user, { 
    userAgent: req.headers['user-agent'], 
    ip: req.ip || req.connection.remoteAddress 
  });
  
  Logger.info(`User registered successfully: ${user._id}`);
  
  const response = ApiResponse.created({
    user: { 
      id: user._id, 
      email: user.email, 
      name: user.name, 
      roles: user.roles,
      createdAt: user.createdAt
    }, 
    tokens
  }, 'User registered successfully');
  
  res.status(response.statusCode).json(response);
});

export const login = asyncHandler(async (req, res) => {
  const { email, password } = req.body;
  
  Logger.info(`Login attempt for email: ${email}`);
  
  const user = await User.findOne({ email });
  if (!user) {
    Logger.warn(`Login failed - user not found: ${email}`);
    throw ApiError.unauthorized('Invalid credentials');
  }
  
  const ok = await verifyPassword(password, user.passwordHash);
  if (!ok) {
    Logger.warn(`Login failed - invalid password: ${email}`);
    throw ApiError.unauthorized('Invalid credentials');
  }
  
  user.lastLoginAt = new Date();
  await user.save();
  
  const tokens = await issueTokens(user, { 
    userAgent: req.headers['user-agent'], 
    ip: req.ip || req.connection.remoteAddress 
  });
  
  Logger.info(`User logged in successfully: ${user._id}`);
  
  const response = ApiResponse.success({
    user: { 
      id: user._id, 
      email: user.email, 
      name: user.name, 
      roles: user.roles,
      lastLoginAt: user.lastLoginAt
    }, 
    tokens
  }, 'Login successful');
  
  res.status(response.statusCode).json(response);
});

export const refresh = asyncHandler(async (req, res) => {
  const { refreshToken } = req.body;
  
  if (!refreshToken) {
    throw ApiError.badRequest('Refresh token is required');
  }
  
  const tokens = await rotateRefreshToken(refreshToken, { 
    userAgent: req.headers['user-agent'], 
    ip: req.ip || req.connection.remoteAddress 
  });
  
  Logger.info('Token refresh successful');
  
  const response = ApiResponse.success({ tokens }, 'Token refreshed successfully');
  res.status(response.statusCode).json(response);
});

export const logout = asyncHandler(async (req, res) => {
  const userId = req.userId;
  
  await revokeAllUserTokens(userId);
  
  Logger.info(`User logged out: ${userId}`);
  
  const response = ApiResponse.success(null, 'Logout successful');
  res.status(response.statusCode).json(response);
});

export const me = asyncHandler(async (req, res) => {
  const user = await User.findById(req.userId).select('email name roles createdAt updatedAt lastLoginAt');
  
  if (!user) {
    throw ApiError.notFound('User not found');
  }
  
  const response = ApiResponse.success({
    user: { 
      id: user._id, 
      email: user.email, 
      name: user.name, 
      roles: user.roles, 
      createdAt: user.createdAt, 
      updatedAt: user.updatedAt,
      lastLoginAt: user.lastLoginAt
    }
  }, 'User profile retrieved successfully');
  
  res.status(response.statusCode).json(response);
});

export const userStats = asyncHandler(async (req, res) => {
  const data = await activeTokenCountByUser();
  
  const response = ApiResponse.success({ 
    stats: data,
    timestamp: new Date().toISOString()
  }, 'User statistics retrieved successfully');
  
  res.status(response.statusCode).json(response);
});
