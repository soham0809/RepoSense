import { createServer } from 'http';
import app from './app.js';

const PORT = process.env.PORT ? parseInt(process.env.PORT, 10) : 3000;

const server = createServer(app);
server.listen(PORT, () => {
  // eslint-disable-next-line no-console
  console.log(`auth-service listening on :${PORT}`);
});
