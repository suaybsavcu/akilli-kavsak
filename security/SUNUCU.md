# Sunucuya kurulum (HTTPS)

Kendi bilgisayarınızda denemek için bu belgeye gerek yok, kökteki `docker compose up --build` yeterli.

## Nasıl çalışır?

```
internet ──443──> Caddy ──/api/*──> backend:8000
                    └────diğer───> frontend:3000
```

- Dışarıya yalnızca **80** ve **443** açılır. Backend ve panele doğrudan erişilemez.
- Caddy sertifikayı kendisi alır ve yeniler. `http://` adresi `https://`'e yönlenir.
- `/docs` ve `/openapi.json` dışarıdan açılmaz.

## Gerekenler

- Docker Compose 2.24.4 ya da üstü
- Sunucuyu gösteren bir alan adı (DNS `A` kaydı)
- Güvenlik duvarında 80 ve 443 açık

## Kurulum

```bash
cp backend/.env.example backend/.env     # yalnızca API_KEYS doldurun
export ALAN_ADI=kavsak.ornek.com
docker compose -f docker-compose.yml -f docker-compose.sunucu.yml up -d --build
```

`FRONTEND_ORIGIN` ve panelin API adresi `ALAN_ADI`'ndan üretilir. Alan adı değişirse `--build` ile yeniden başlatın, çünkü adres panele derleme sırasında gömülür.

Alan adı olmadan denemek için `ALAN_ADI=kavsak.localhost` yazın. Caddy kendi imzaladığı bir sertifika kullanır, tarayıcı uyarı verir.

## İstemci IP'si

İstek sınırı ve denetim logu istemcinin IP'sine bakar. Vekil arkasında bütün istekler Caddy'den gelir, bu yüzden:

1. Caddy, istemcinin gönderdiği `X-Forwarded-For` başlığını atar ve yerine bağlantının gerçek IP'sini yazar.
2. uvicorn bu başlığa yalnızca Caddy'nin adresinden (`FORWARDED_ALLOW_IPS=172.30.57.10`) gelirse güvenir.

`FORWARDED_ALLOW_IPS=*` **yazmayın**: başka bir yoldan backend'e ulaşan biri IP uydurup istek sınırını aşabilir.

Caddy'nin önüne bir katman daha (Cloudflare, belediyenin vekili) konursa herkes o katmanın IP'siyle görünür. O zaman `Caddyfile`'a `trusted_proxies` eklenmeli.

## Kurulumdan sonra kontrol

```bash
curl -I  http://$ALAN_ADI                                  # 308, https'e yönlenir
curl     https://$ALAN_ADI/api/health                      # {"durum":"ayakta"}
curl -o /dev/null -w "%{http_code}\n" -X POST https://$ALAN_ADI/api/simulasyonlar \
  -H 'Content-Type: application/json' -d '{"senaryo":"gece"}'   # 401
curl -m 5 http://$ALAN_ADI:8000/api/health                 # bağlanamamalı
```

Denetim logundaki `ip` alanı sizin IP'niz olmalı, `172.30.57.10` değil. Ardından [MANUEL_TEST.md](MANUEL_TEST.md) listesini uygulayın.

## OWASP ZAP taraması (2026-12-26, yerel kurulum)

API'ye etkin tarama (`zap-api-scan`, geçerli anahtarla) ve panele temel tarama (`zap-baseline`) yapıldı. Hata (FAIL) çıkmadı.

| Uyarı | Karar |
|---|---|
| CSP ve `Permissions-Policy` yok, `X-Powered-By` görünüyor | `Caddyfile`'da düzeltildi |
| `/api/simulasyonlar` `503` dönüyor | Beklenen: eşzamanlı simülasyon sınırı |
| Diğerleri (önbellek, `Cross-Origin-*` başlıkları) | Kabul edildi: çerez ya da kişisel veri içeren sayfa yok |

Gerçek sunucuda kurulumdan sonra tekrarlanmalı. Yalnızca kendi sunucunuzu tarayın.
