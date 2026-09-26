# ── Stage 1: Build the React UI ──────────────────────────────────────────────
FROM node:22-alpine AS ui-builder

WORKDIR /ui

COPY ui/package*.json ./
RUN npm install

COPY ui/ ./
RUN npm run build


# ── Stage 2: Compile the API TypeScript ──────────────────────────────────────
FROM node:22-alpine AS api-builder

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY tsconfig.json ./
COPY src/ ./src/
RUN npm run build


# ── Stage 3: Runtime image ───────────────────────────────────────────────────
FROM node:22-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install --omit=dev

# Copy compiled API
COPY --from=api-builder /app/dist ./dist

# Copy built React UI into dist/public/ where serveStatic reads from
COPY --from=ui-builder /ui/dist ./dist/public

ENV PORT=3000
EXPOSE 3000

CMD ["node", "dist/index.js"]
