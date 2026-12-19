# Frontend imaji (Next.js). Calistirma: kokte `docker compose up --build`
#
# NEXT_PUBLIC_API_URL derleme sirasinda koda gomulur (tarayici bu adrese istek atar),
# bu yuzden calisirken degil build sirasinda verilir: compose'daki build.args.
# Taban imaj digest ile sabit; Dependabot (docker) gunceller.

# ---- 1) bagimliliklar
FROM node:22-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS bagimliliklar
WORKDIR /app
COPY package.json package-lock.json ./
# --ignore-scripts: paketlerin kurulum betikleri calismaz (tedarik zinciri saldirilarinin sik yolu)
RUN npm ci --ignore-scripts

# ---- 2) derleme
FROM node:22-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS derleme
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
COPY --from=bagimliliklar /app/node_modules ./node_modules
COPY . .
RUN npm run build

# ---- 3) calisma: yalnizca uretim bagimliliklari ve derlenmis cikti
FROM node:22-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS calisma
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts && npm cache clean --force
COPY --from=derleme /app/.next ./.next
COPY --from=derleme /app/next.config.ts ./next.config.ts

# node imajindaki hazir, root olmayan kullanici
USER node
EXPOSE 3000
CMD ["node_modules/.bin/next", "start", "-p", "3000"]
