import mongoose, { Schema } from 'mongoose';

const TokenSchema = new Schema(
  {
    user: { type: Schema.Types.ObjectId, ref: 'User', required: true, index: true },
    tokenId: { type: String, required: true, index: true, unique: true },
    type: { type: String, enum: ['refresh'], default: 'refresh' },
    hashedToken: { type: String },
    expiresAt: { type: Date, required: true, index: true },
    revokedAt: { type: Date },
    replacedByTokenId: { type: String },
    userAgent: { type: String },
    ip: { type: String },
  },
  { timestamps: { createdAt: true, updatedAt: false } }
);

TokenSchema.index({ user: 1, tokenId: 1 }, { unique: true });

export const Token = mongoose.models.Token || mongoose.model('Token', TokenSchema);
