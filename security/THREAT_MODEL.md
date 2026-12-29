# Tehdit modeli

**Sahibi:** Rumet · **Son güncelleme:** 2026-12-17 · **Kapsam:** Faz 2 (simülasyon + API + panel), Faz 4-5 için ön notlar

Bu belge şu üç soruyu cevaplar:
1. Neyi koruyoruz?
2. Kim, nereden, nasıl saldırabilir?
3. Buna karşı ne yaptık, ne yapmamız gerekiyor?

Yöntem olarak **STRIDE** kullanıyoruz.

Bu bir yaşayan belgedir. Mimaride bir şey değişirse (yeni uç, kamera, sahadaki sinyal bağlantısı) önce bu belge güncellenir.

---

## 1. Neyi koruyoruz? (varlıklar)

| Varlık | Neden önemli | Bugün | Faz 5 (pilot) |
|---|---|---|---|
| **Trafik ışığının kontrolü** | Yanlış bir faz kararı kazaya yol açabilir. **En kritik varlık.** | Yok, yalnızca simülasyon var | Var |
| API anahtarları | Simülasyon başlatma yetkisi verir, ileride daha fazlasını | `.env` içinde | Sunucuda |
| Eğitilmiş model (`ai/models/`) | Değiştirilirse AI kötü niyetli kararlar verebilir | Repoda | Sahadaki cihazda |
| Sayım verisi (kamera ve sensör) | AI'ın kararı bu veriye dayanır | Simülasyon üretiyor | Kameradan gelir |
| Kamera görüntüleri | Kişisel veri (KVKK): plaka, yüz | Yok | Var |
| Denetim logu | Olay sonrası "ne oldu?" sorusunun tek kaynağı. IP adresi içerir | `backend/logs/` | Sunucuda |
| Sunucu kaynakları (CPU) | Simülasyon pahalı; tükenirse hizmet durur | Var | Var |

## 2. Güven sınırları

```
  İnternet / tarayıcı                 Sunucu                               Saha (Faz 5)
 ┌────────────────────┐  HTTPS   ┌──────────────────────────────┐       ┌─────────────────────┐
 │ Panel (Atacan)     │ ───────▶ │ backend (FastAPI)            │       │ Kamera              │
 │ Herhangi bir istemci│ ──▶ [A] │   auth · rate limit · CORS   │       │   │                 │
 └────────────────────┘          │   │                          │       │   ▼ [C]             │
                                 │   ▼ [B]                      │       │ Sayım → AI ajanı    │
                                 │ ai/servis.py → SUMO          │       │   │                 │
                                 └──────────────────────────────┘       │   ▼ [D] fail-safe   │
                                                                        │ Sinyal kontrolcüsü  │
                                                                        └─────────────────────┘
```

- **[A] İnternet ile API arası:** Dışarıdan gelen her şey güvenilmezdir. Asıl savunma hattı burası.
- **[B] Backend ile AI arası:** Aynı süreç (process) içinde çalışırlar. Backend'e gelen girdi AI'a ulaşmadan önce doğrulanmış olmalı.
- **[C] Kamera ile sayım arası:** Görüntü fiziksel dünyadan gelir ve fiziksel olarak manipüle edilebilir.
- **[D] AI ile sinyal arası:** AI'ın kararı ışığa ulaşmadan önce AI'dan bağımsız kurallarla denetlenir (fail-safe).

---

## 3. Tehditler (STRIDE)

**S**poofing (kimlik taklidi) · **T**ampering (veriyi değiştirme) · **R**epudiation (inkâr) · **I**nformation disclosure (bilgi sızıntısı) · **D**enial of service (hizmeti engelleme) · **E**levation of privilege (yetki yükseltme)

Durum: ✅ yapıldı · 🟡 kısmen · ❌ yapılacak

### T1. API'ye yetkisiz erişim: S, E

| | |
|---|---|
| **Senaryo** | Anahtarı olmayan biri simülasyon başlatır. İleride benzer bir uç sinyal programını değiştirebilir. |
| **Etki** | Bugün: kaynak tüketimi. Faz 5: ışık kontrolü. |
| **Önlemler** | ✅ Yazma uçlarında `X-API-Key` zorunlu, yoksa ya da yanlışsa `401` (`auth.py`). |
| | ✅ Sabit zamanlı karşılaştırma: zamanlama saldırısıyla anahtar tahmin edilemez. |
| | ✅ `API_KEYS` boşsa her istek reddedilir (güvenli varsayılan). |
| | ✅ Eksik ve yanlış anahtara aynı cevap döner: saldırgan hangisi olduğunu anlayamaz. |
| | ✅ IP başına istek sınırı anahtar kontrolünden önce çalışır: deneme-yanılma yavaşlar. |
| | ✅ Anahtar rotasyonu: birden çok anahtar aynı anda geçerli olabilir. |
| **Açık kalan** | ❌ Tek seviye yetki var. "Simülasyon başlatabilir" ile "sinyal programını değiştirebilir" ayrı roller olmalı (Faz 5 öncesi). |
| | ❌ Anahtarların süresi dolmuyor. |
| | ✅ Docker: portlar yalnızca `127.0.0.1`'e açık, konteyner root değil, dosya sistemi salt okunur, tüm Linux yetkileri kapalı, `.env` imaja girmiyor. |
| | 🟡 HTTPS: `docker-compose.sunucu.yml` önüne Caddy koyar, anahtar ağda şifreli gider, istemci IP'si yalnızca vekilden okunur ([SUNUCU.md](SUNUCU.md)). Gerçek bir sunucuda henüz denenmedi. |

### T2. Hizmeti engelleme (DoS): D

| | |
|---|---|
| **Senaryo** | Biri binlerce istek atar ya da çok sayıda simülasyon başlatıp CPU'yu tüketir. Panel ve API cevap veremez hâle gelir. |
| **Önlemler** | ✅ IP başına 60 istek/dk, anahtar başına 5 başlatma/dk. Aşılırsa `429` + `Retry-After`. |
| | ✅ Aynı anda en fazla 2 simülasyon çalışır (`MAX_ESZAMANLI_SIMULASYON`). Fazlası `503` alır. |
| | ✅ Her simülasyon ayrı bir süreçte çalışır ve en fazla 600 sn sürebilir (`SIMULASYON_ZAMAN_ASIMI_SN`). Süre aşılırsa süreç **ve başlattığı SUMO** birlikte öldürülür (Linux'ta süreç grubu, Windows'ta `taskkill /T`), kapasite boşalır. SUMO çökerse API ayakta kalır. |
| | ✅ Bellekte tutulan kayıt sayısının üst sınırı var (1000). |
| | ✅ Log şişirmeye karşı sınır aşımı pencere başına yalnızca bir kez loglanır. |
| **Açık kalan** | 🟡 Sayaçlar bellekte. Birden fazla worker ya da sunucu olursa ortak bir depo (Redis) gerekir. |
| | ❌ Ağ seviyesinde büyük saldırıya karşı koruma yok (Cloudflare gibi). Belediye ortamında değerlendirilmeli. |
| | ⚠️ Sahada DoS'un bedeli farklı: API çökerse **ışıklar durmamalı**. Ancak fail-safe (T4) sayesinde sabit programa dönülür. |

### T3. Sahte sayım verisi: T, S

| | |
|---|---|
| **Senaryo** | AI'ın gördüğü kuyruk ve bekleme verisi manipüle edilir. Örnekler: kamera açısının değiştirilmesi, kameranın önüne bir şey konması, YOLO'yu yanıltan desenler (adversarial örnekler), sayım verisinin ağda değiştirilmesi. AI bir yönü sürekli kırmızıda tutar. |
| **Etki** | Trafik sıkışıklığı. En kötü durumda acil durum araçlarının gecikmesi. |
| **Önlemler** | ✅ Bugün sayım verisi yalnızca SUMO'dan geliyor, dışarıdan girdi yok. API yalnızca 4 sabit senaryo adını kabul ediyor (`Literal` + `extra="forbid"`). |
| **Açık kalan (Faz 4)** | ❌ Makul olmayan değerleri reddetmek: fiziksel kapasitenin üstünde kuyruk, ani sıçramalar. |
| | ❌ Bir yönden uzun süre veri gelmemesi ya da sabit veri gelmesi alarm üretmeli. |
| | ❌ Kamera ile sayım servisi arasındaki bağlantı kimlik doğrulamalı ve şifreli olmalı. |
| | ❌ Her yöne en fazla bekleme süresi: AI ne derse desin hiçbir yön X saniyeden uzun kırmızıda kalmamalı (fail-safe kuralı). |

### T4. Sinyal bağlantısının ele geçirilmesi: T, E

| | |
|---|---|
| **Senaryo** | Saldırgan AI ile sinyal kontrolcüsü arasındaki bağlantıyı ele geçirir ya da AI'ın kendisini değiştirir. Örnekler: model dosyasının değiştirilmesi, `servis.py`'ye kod eklenmesi. Çelişkili yeşiller ya da çok kısa fazlar üretmeye çalışır. |
| **Etki** | **En ağır senaryo:** can güvenliği. |
| **Önlemler** | ✅ Mimari kural ([mimari.md](../docs/ekip/mimari.md)): AI hiçbir zaman son karar verici değildir. En az 10 sn yeşil ve 3 sn sarı kuralları AI'dan bağımsız bir bekçi tarafından denetlenir. Kural dışı karar gelirse ya da 15 sn cevap gelmezse sistem sabit programa döner. Bekçi `ai/src/bekci.py`'de, dışarıdan testleri her PR'da CI'da çalışır. Kurallar: [FAIL_SAFE.md](FAIL_SAFE.md). |
| | ✅ `main` dalı yalnızca PR ve onayla değişir. CODEOWNERS'a göre `ai/` klasörünü yalnızca Şuayb onaylar. |
| | ✅ CI her PR'da testleri ve bağımlılık taramasını çalıştırır. |
| **Açık kalan** | 🟡 Sinyalin şu anki fazı okunamazsa bekçi sabit programa geçmiyor (Şuayb, [FAIL_SAFE.md](FAIL_SAFE.md)). Sahaya çıkmadan kapatılmalı. |
| | ❌ Sahada çelişkili yeşil yakmayı **donanım** seviyesinde engelleyen bir çatışma monitörü (conflict monitor) olmalı. Yazılım ne derse desin bu katman korunmalı. Belediyeye sorulacak. |
| | ❌ Model dosyasının bütünlüğü: yüklemeden önce özet (hash) kontrolü ya da imza. |
| | ❌ Sinyal kontrolcüsü ağı internetten ayrılmalı. AI sinyale yalnızca tek yönlü ve dar bir protokolle bağlanmalı. |
| | ❌ `ai/` klasöründe pickle ya da zip modelleri yalnızca güvenilir kaynaktan yüklenmeli: güvenilmeyen bir model dosyası kod çalıştırabilir. |

### T5. Gizli bilgi sızıntısı: I

| | |
|---|---|
| **Senaryo** | API anahtarı repoya, loga ya da hata mesajına sızar. |
| **Önlemler** | ✅ `.env` ve `.env.*` dosyaları `.gitignore`'da; repoya yalnızca `.env.example` girer. |
| | ✅ Denetim loguna anahtarın kendisi değil parmak izi (`anahtar_id`) yazılır. Gizli alan adları kodla engellenir. |
| | ✅ Hata durumunda istemciye iç ayrıntı (dosya yolu, yığın izi) gösterilmez. |
| | ✅ `run_id` `uuid4`'tür: başkasının çalışması tahmin edilerek görülemez. |
| | ✅ `SECURITY.md`: açıklar gizli kanaldan bildirilir. |
| | ✅ Repo geçmişinin tamamı `gitleaks` ile tarandı (2026-12-18, 28 commit, bulgu yok). CI her PR'da tüm geçmişi yeniden tarar. |
| **Açık kalan** | ❌ GitHub secret scanning ve push protection (repo ayarı, Şuayb). Açık olup olmadığı yalnızca admin tarafından görülebiliyor. |

### T6. İnkâr: R

| | |
|---|---|
| **Senaryo** | "O simülasyonu ben başlatmadım" ya da bir olaydan sonra "ışık neden öyle davrandı?" sorusuna cevap verilemez. |
| **Önlemler** | ✅ Denetim logu (`denetim.py`) şunları JSON Lines olarak kaydeder: zaman (UTC), olay, anahtar kimliği, IP, `run_id`. Kaydedilen olaylar: başlatma, bitiş, hata, yetkisiz deneme, sınır aşımı. Log enjeksiyonuna karşı korumalıdır. |
| **Açık kalan** | ❌ Log dosyası sunucuda değiştirilebilir. Faz 5'te loglar yalnızca eklenebilir (append-only) ayrı bir yere gönderilmeli. |
| | ❌ Her anahtarın kime ait olduğunun kaydı tutulmalı (anahtar kimliği → kişi). |
| | ❌ Faz 5'te her faz kararı loglanmalı: kaynak (`ai` ya da `sabit_yedek`) ve kararın gerekçesi (kuyruklar). |

### T7. Tarayıcı üzerinden saldırı (CSRF ve CORS): S

| | |
|---|---|
| **Senaryo** | Kötü niyetli bir site, ziyaretçisinin tarayıcısı üzerinden API'mize istek attırır. |
| **Önlemler** | ✅ CORS yalnızca `FRONTEND_ORIGIN` adresine izin verir, `*` yasak. |
| | ✅ Çerez değil başlık (`X-API-Key`) kullanılıyor: tarayıcı anahtarı kendiliğinden eklemez, bu yüzden klasik CSRF işlemez. |
| **Açık kalan** | ⚠️ Panelin API anahtarını tarayıcıda tutmaması gerekir: tarayıcıdaki her şey kullanıcıya görünür. Panel simülasyon başlatacaksa bunu kendi sunucu tarafı (Next.js API route) üzerinden yapmalı. Atacan'la konuşulacak. |

### T8. Tedarik zinciri: T

| | |
|---|---|
| **Senaryo** | Kullandığımız bir paketin kötü niyetli ya da açıklı bir sürümü çıkar. |
| **Önlemler** | ✅ Dependabot haftalık tarar (pip ve GitHub Actions). |
| | ✅ CI her PR'da `pip-audit` çalıştırır. |
| | ✅ CI en az yetkiyle çalışır (`contents: read`). |
| | ✅ Backend'in doğrudan bağımlılıkları `==` ile sabitlendi, Dependabot günceller. |
| | ✅ Docker imajı `requirements.lock`'tan kurulur: dolaylı paketler de sabit, indirilen her dosyanın özeti (hash) denetlenir. |
| | ✅ Actions etiketle değil commit SHA ile sabitlendi. |
| | ✅ CodeQL statik analizi her PR'da ve haftalık çalışır (Python + iş akışı dosyaları). |
| **Açık kalan** | 🟡 `ai/requirements.txt` sürümleri sabitliyor, ama bazı dolaylı paketler (`pandas` gibi) sabit değil ve dosya özeti (hash) denetlenmiyor. |

### T9. Kişisel veri (KVKK): I

Faz 4 kamerasıyla başlar. Plaka ve yüz görüntüleri kişisel veridir.

- Görüntü cihazda işlenmeli, yalnızca sayılar dışarı çıkmalı.
- Saklanacaksa bulanıklaştırılmalı (bu kodu Şuayb yazacak).
- Saklama süresi kısa tutulmalı.
- Ayrıntılar: [KVKK.md](KVKK.md).

Bugün de denetim logu **IP adresi** içerdiği için kişisel veri sayılır. Bu yüzden repoya girmez ve saklama süresi belirlenmelidir.

---

## 4. Öncelik sırası

| # | İş | Kim | Neden önce |
|---|---|---|---|
| 1 | Fail-safe bekçisi ve testi (✅, faz okunamama durumu kaldı) | Şuayb + Rumet | T4: can güvenliği |
| 2 | Secret scanning, push protection, dal kuralı (CI zorunlu) | Şuayb (repo ayarı) | T5, T4: düşük emek, yüksek fayda |
| 3 | HTTPS + ters vekil (dosyalar ✅, gerçek sunucuda deneme) | Rumet | T1: anahtar ağda düz gitmesin |
| 4 | Panelin anahtar tutmaması | Atacan + Rumet | T7 |
| 5 | Sürüm sabitleme + Actions SHA | Rumet | T8 |
| 6 | Rol ayrımı, anahtar süresi, ayrı log deposu | Rumet | T1, T6: Faz 5 öncesi |
| 7 | Sayım verisi makullük kontrolleri, en fazla kırmızı süresi | Şuayb | T3: Faz 4 |
| 8 | Donanım çatışma monitörü, ağ ayrımı | Belediye ile | T4: Faz 5 |
