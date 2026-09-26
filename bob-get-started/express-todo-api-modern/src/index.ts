import { Hono } from 'hono';
import { serve } from '@hono/node-server';
import { serveStatic } from '@hono/node-server/serve-static';
import todos from './routes/todos.js';

const app = new Hono();
const PORT = Number(process.env.PORT) || 3000;

// API routes first so they take priority over static middleware
app.route('/api/todos', todos);

// Serve the Vite-built React frontend from dist/public/
app.use('/*', serveStatic({ root: './dist/public' }));

// SPA fallback: serve index.html for any unmatched route
app.use('/*', serveStatic({ path: './dist/public/index.html' }));

serve({ fetch: app.fetch, port: PORT }, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Try: http://localhost:${PORT}/api/todos`);
});
