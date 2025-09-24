import Link from 'next/link';

export default function Home() {
  return (
    <div className="space-y-3">
      <p>Welcome. Please authenticate to continue.</p>
      <div className="flex gap-3">
        <Link className="btn btn-primary" href="/login">Login</Link>
        <Link className="btn" href="/register">Register</Link>
      </div>
    </div>
  );
}
