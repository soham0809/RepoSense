'use client';
import { useState } from 'react';
import { AUTH_URL, apiFetch } from '../../lib/api';
import { useAuth } from '../../store/auth';
import Link from 'next/link';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | undefined>();
  const setToken = useAuth((s) => s.setToken);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(undefined);
    try {
      const data = await apiFetch(`${AUTH_URL}/login`, { method: 'POST', body: JSON.stringify({ email, password }) });
      setToken(data.tokens.accessToken);
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold">Login</h2>
      {error && <div className="text-red-600 text-sm">{error}</div>}
      <form onSubmit={onSubmit} className="space-y-3">
        <div>
          <label className="label">Email</label>
          <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </div>
        <div>
          <label className="label">Password</label>
          <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </div>
        <button className="btn" type="submit">Sign in</button>
      </form>
      <p className="text-sm">No account? <Link href="/register" className="text-blue-600">Register</Link></p>
    </div>
  );
}
