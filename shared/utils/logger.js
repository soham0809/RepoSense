/**
 * Centralized logging utility
 * Industry-ready logging with different levels and structured output
 */

import { createLogger, format, transports } from 'winston';

const { combine, timestamp, errors, json, colorize, simple } = format;

// Define log levels
const levels = {
  error: 0,
  warn: 1,
  info: 2,
  http: 3,
  debug: 4,
};

// Define colors for each level
const colors = {
  error: 'red',
  warn: 'yellow',
  info: 'green',
  http: 'magenta',
  debug: 'white',
};

// Tell winston that you want to link the colors
import winston from 'winston';
winston.addColors(colors);

// Choose the aspect of your log customizing the log format
const logFormat = combine(
  timestamp({ format: 'YYYY-MM-DD HH:mm:ss:ms' }),
  errors({ stack: true }),
  json()
);

// Define which transports the logger must use
const logTransports = [
  // Allow console logging
  new transports.Console({
    format: combine(
      colorize({ all: true }),
      simple()
    ),
  }),
  // Allow file logging
  new transports.File({
    filename: 'logs/error.log',
    level: 'error',
  }),
  new transports.File({
    filename: 'logs/combined.log',
  }),
];

// Create the logger
const Logger = createLogger({
  level: process.env.LOG_LEVEL || 'info',
  levels,
  format: logFormat,
  transports: logTransports,
});

// Create a stream object with a 'write' function that will be used by morgan
Logger.stream = {
  write: (message) => Logger.http(message.trim()),
};

export default Logger;

// Helper functions for different log levels
export const logError = (message, error = null) => {
  if (error) {
    Logger.error(message, { error: error.stack || error });
  } else {
    Logger.error(message);
  }
};

export const logWarn = (message, meta = {}) => {
  Logger.warn(message, meta);
};

export const logInfo = (message, meta = {}) => {
  Logger.info(message, meta);
};

export const logDebug = (message, meta = {}) => {
  Logger.debug(message, meta);
};

export const logHttp = (message, meta = {}) => {
  Logger.http(message, meta);
};
