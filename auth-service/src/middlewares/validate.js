import createError from 'http-errors';

export default function validate(schema) {
  return (req, _res, next) => {
    const { error } = schema.validate(req.body, { abortEarly: false, stripUnknown: true });
    if (error) return next(createError(400, error.details.map(d => d.message).join(', ')));
    return next();
  };
}
