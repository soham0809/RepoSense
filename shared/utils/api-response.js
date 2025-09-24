/**
 * Standard API Response and Error Handlers
 * Industry-ready response wrappers for consistent API responses
 */

export class ApiResponse {
  constructor(success = true, message = '', data = null, statusCode = 200) {
    this.success = success;
    this.message = message;
    this.data = data;
    this.statusCode = statusCode;
    this.timestamp = new Date().toISOString();
  }

  static success(data = null, message = 'Success', statusCode = 200) {
    return new ApiResponse(true, message, data, statusCode);
  }

  static error(message = 'Internal Server Error', statusCode = 500, data = null) {
    return new ApiResponse(false, message, data, statusCode);
  }

  static created(data = null, message = 'Resource created successfully') {
    return new ApiResponse(true, message, data, 201);
  }

  static notFound(message = 'Resource not found') {
    return new ApiResponse(false, message, null, 404);
  }

  static unauthorized(message = 'Unauthorized access') {
    return new ApiResponse(false, message, null, 401);
  }

  static forbidden(message = 'Access forbidden') {
    return new ApiResponse(false, message, null, 403);
  }

  static badRequest(message = 'Bad request', data = null) {
    return new ApiResponse(false, message, data, 400);
  }

  static conflict(message = 'Resource conflict') {
    return new ApiResponse(false, message, null, 409);
  }

  static validationError(errors = [], message = 'Validation failed') {
    return new ApiResponse(false, message, { errors }, 422);
  }
}

export class ApiError extends Error {
  constructor(message, statusCode = 500, data = null) {
    super(message);
    this.name = 'ApiError';
    this.statusCode = statusCode;
    this.data = data;
    this.timestamp = new Date().toISOString();
    Error.captureStackTrace(this, this.constructor);
  }

  static badRequest(message = 'Bad request', data = null) {
    return new ApiError(message, 400, data);
  }

  static unauthorized(message = 'Unauthorized') {
    return new ApiError(message, 401);
  }

  static forbidden(message = 'Forbidden') {
    return new ApiError(message, 403);
  }

  static notFound(message = 'Not found') {
    return new ApiError(message, 404);
  }

  static conflict(message = 'Conflict') {
    return new ApiError(message, 409);
  }

  static validationError(message = 'Validation failed', errors = []) {
    return new ApiError(message, 422, { errors });
  }

  static internal(message = 'Internal server error') {
    return new ApiError(message, 500);
  }
}

/**
 * Async handler wrapper for Express routes
 * Catches async errors and passes them to error middleware
 */
export function asyncHandler(fn) {
  return (req, res, next) => {
    Promise.resolve(fn(req, res, next)).catch(next);
  };
}

/**
 * Global error handler middleware
 */
export function globalErrorHandler(err, req, res, next) {
  let error = { ...err };
  error.message = err.message;

  // Log error
  console.error(`Error ${err.message}:`, err);

  // Mongoose bad ObjectId
  if (err.name === 'CastError') {
    const message = 'Resource not found';
    error = new ApiError(message, 404);
  }

  // Mongoose duplicate key
  if (err.code === 11000) {
    const message = 'Duplicate field value entered';
    error = new ApiError(message, 400);
  }

  // Mongoose validation error
  if (err.name === 'ValidationError') {
    const message = Object.values(err.errors).map(val => val.message);
    error = new ApiError('Validation Error', 400, message);
  }

  // JWT errors
  if (err.name === 'JsonWebTokenError') {
    const message = 'Invalid token';
    error = new ApiError(message, 401);
  }

  if (err.name === 'TokenExpiredError') {
    const message = 'Token expired';
    error = new ApiError(message, 401);
  }

  const response = ApiResponse.error(
    error.message || 'Server Error',
    error.statusCode || 500,
    process.env.NODE_ENV === 'development' ? { stack: err.stack } : null
  );

  res.status(error.statusCode || 500).json(response);
}

/**
 * 404 handler middleware
 */
export function notFoundHandler(req, res, next) {
  const error = new ApiError(`Not found - ${req.originalUrl}`, 404);
  next(error);
}
