# Rumet — Backend (yazma ve koruma tarafı) + Siber güvenlik

**Klasörler:** `backend/` (Yakup ile ortak) ve `security/` · **GitHub:** [@rumetsasmaz](https://github.com/rumetsasmaz)

## Sorumluluk

Backend ikiye bölündü:
- **Yakup:** veriyi okuyup gösteren uçlar (`GET`, WebSocket)
- **Rumet:** veriyi değiştiren ve sistemi koruyan her şey: simülasyon başlatma, kimlik doğrulama, istek sınırı, log, Docker ve otomatik testler

Trafik ışığı **kritik altyapıdır**. Rumet'in işi hem backend'in güvenli tarafını yazmak hem de bunu belgeyle gösterebilmek.

## Görevler

### Sprint 1 — Temel
- [ ] Repo güvenlik ayarları: Dependabot (pip + npm), secret scanning, `SECURITY.md` — *Dependabot ve `SECURITY.md` hazır; secret scanning ayarını Şuayb açacak*
- [x] `backend/auth.py`: API anahtarı ile kimlik doğrulama (başlangıç için yeterli). Yakup'un iskeletine bağlanır
- [x] `backend/.env.example`: hangi gizli değerlerin gerektiği (değerler değil, yalnızca adları)

### Sprint 2 — Backend'in yazma tarafı
- [x] `POST /api/simulasyonlar`: senaryo al, simülasyonu arka planda başlat, hemen `run_id` dön (yalnızca anahtarla)
- [x] `GET /api/simulasyonlar/{run_id}`: durum (`bekliyor` / `calisiyor` / `bitti` / `hata`) ve sonuç
- [x] İstek sınırı (rate limit) ve CORS: yalnızca frontend adresine izin
- [x] Denetim logu: kim, ne zaman, hangi simülasyonu başlattı
- [ ] Fail-safe testi: AI cevap vermezse / kural dışı karar verirse sabit programa dönüyor mu (bekçiyi Şuayb yazar, Rumet dışarıdan test eder; `ai/` koduna dokunmaz) — *kurallar ve test planı: [FAIL_SAFE.md](../../security/FAIL_SAFE.md); bekçi kodunu bekliyor (#13)*

### Sprint 3 — Paketleme
- [ ] `backend/Dockerfile` + kökte `docker-compose.yml` (backend + frontend), CommunityHub'daki gibi — *dosyalar hazır; Yakup'un `main.py`'sini bekliyor (#11)*
- [x] GitHub Actions: her PR'da `pytest` + `pip-audit` + `npm audit`
- [x] `security/THREAT_MODEL.md`: kısa tehdit modeli. En az: sahte sayım verisi, API'ye yetkisiz erişim, DoS, sinyal bağlantısının ele geçirilmesi

### Sonra (zaman olursa)
- OWASP ZAP taraması — *yerel kurulumda yapıldı ([SUNUCU.md](../../security/SUNUCU.md)); gerçek sunucuda tekrarlanacak*
- KVKK notu: kamera görüntüsü saklama kuralları (bulanıklaştırma kodunu Şuayb yazar)
- Belediye için kısa "güvenlik özeti"

## Git

Rehber: [git-rehberi.md](git-rehberi.md)

- [x] Git'i kur, `user.name` / `user.email` ayarla, davetini kabul et, repoyu `clone`la
- [x] **İlk PR (ısınma):** `SECURITY.md` dosyasını ekle → dal: `rumet/security-md`
- [x] Her iş için ayrı dal ve PR: `rumet/api-anahtari`, `rumet/rate-limit`, `rumet/docker`
- [x] Repoda sızmış gizli bilgi var mı diye geçmişi tara (`gitleaks` ya da GitHub secret scanning). Bulursan: anahtarı **önce iptal et**, sonra Şuayb'a haber ver
- [ ] GitHub Actions kurunca PR'larda testler kırmızıysa merge edilmesin diye Şuayb'la birlikte kural ekle — *dal kuralı açık, CI kontrolleri henüz zorunlu değil*
- [ ] Commit imzalama (isteğe bağlı): SSH anahtarıyla `Verified` rozetli commit

## Bitti sayılır, eğer…

Anahtarsız istek `401` alıyor, simülasyon arka planda çalışıp sonucu dönüyor, `docker compose up` ile sistem ayağa kalkıyor, PR'larda testler otomatik çalışıyor.
