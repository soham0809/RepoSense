export const AUTH_URL = process.env.NEXT_PUBLIC_AUTH_URL || 'http://localhost:8004/api/v1/auth';
export const INGEST_URL = process.env.NEXT_PUBLIC_INGEST_URL || 'http://localhost:8001';
export const RAG_URL = process.env.NEXT_PUBLIC_RAG_URL || 'http://localhost:8002';

export async function apiFetch(path: string, options: RequestInit = {}, token?: string) {
  const headers = new Headers(options.headers);
  headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const res = await fetch(path, { ...options, headers, cache: 'no-store' });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}
