FROM node:22-bookworm-slim
WORKDIR /app
# Informe DATABASE_URL e DATABASE_CA_CERT ao rodar (veja o README).
ENV NODE_ENV=production PORT=3000
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY server ./server
COPY web ./web
COPY scripts ./scripts
EXPOSE 3000
USER node
CMD ["node", "server/index.js"]
