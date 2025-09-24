export const metadata = { title: 'InsightSphere', description: 'Codebase Q&A' };
import './globals.css';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="container py-6">
          <h1 className="text-2xl font-bold mb-6">InsightSphere</h1>
          {children}
        </div>
      </body>
    </html>
  );
}
