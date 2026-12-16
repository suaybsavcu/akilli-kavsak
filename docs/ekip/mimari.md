# Mimari ve API sözleşmesi

Bu dosya, dört parçanın birbirine **nasıl bağlandığını** anlatır. Biri bu sözleşmeyi değiştirecekse önce PR açar, diğerleri onaylar.

## Genel akış

```
 ┌──────────────┐     ┌──────────────────────┐     ┌──────────────┐     ┌──────────────┐
 │ Kaynak       │     │ ai/  (Şuayb)         │     │ backend/     │     │ frontend/    │
 │ SUMO simül.  │ ──▶ │ YOLO araç sayımı     │ ──▶ │ Yakup·Rumet· │ ──▶ │ (Atacan)     │
 │ ya da kamera │     │ RL ajanı: faz kararı │     │ FastAPI + DB │     │ Web paneli   │
 └──────────────┘     └──────────────────────┘     └──────────────┘     └──────────────┘
                                 ▲                         ▲                    ▲
                                 └──────── security/ (Rumet): kimlik doğrulama, ─┘
                                           fail-safe, log, güvenlik testleri
```

1. **Kaynak:** Bugün SUMO simülasyonu. Faz 4'te kamera görüntüsü.
2. **AI:** Şerit başına kuyruk ve bekleme bilgisini alır, her 10 sn'de bir "hangi yöne yeşil" kararı verir.
3. **Backend:** AI'ın ürettiği ölçümleri saklar, panele REST ve WebSocket ile sunar, simülasyon çalıştırma isteklerini kuyruğa alır.
4. **Frontend:** Canlı kavşak görünümü, sabit ışık ve AI kıyası, senaryo seçme.

## Altın kural: fail-safe

AI **hiçbir zaman** tek başına ışığı kontrol eden son nokta olmaz. AI cevap vermezse, hatalı ya da anlamsız karar üretirse sistem otomatik olarak **sabit süreli programa** döner. Minimum yeşil (10 sn) ve sarı (3 sn) kuralları AI'dan bağımsız olarak denetlenir. Sahibi: Rumet + Şuayb.

## Teknoloji seçimleri

| Parça | Seçim | Neden |
|---|---|---|
| AI | Python, SUMO, sumo-rl, stable-baselines3, (ileride) Ultralytics YOLO | Mevcut kod bu |
| Backend | Python + FastAPI, SQLite (başlangıç) → PostgreSQL | AI ile aynı dil; model ve SUMO doğrudan çağrılabilir |
| Frontend | Next.js + Tailwind (CommunityHub ile aynı) | Ekip bu yığını zaten tanıyor |
| Güvenlik | GitHub Dependabot, CodeQL, secret scanning, OWASP ZAP | Ücretsiz, repoya gömülü |

Ekip başka bir yığında anlaşırsa bu tablo güncellenir.

## API sözleşmesi (v0)

Tüm yollar `/api` altında. JSON döner.

| Yöntem | Yol | Ne yapar | Kimlik | Yazan |
|---|---|---|---|---|
| GET | `/api/health` | Servis ayakta mı | Yok | Yakup |
| GET | `/api/kavsaklar` | Kayıtlı kavşak listesi | Yok | Atacan |
| GET | `/api/kavsaklar/{id}/ozet` | Sabit ışık vs AI kıyas sonuçları | Yok | Yakup |
| WS | `/api/ws/kavsaklar/{id}` | Canlı durum: aktif faz, şerit kuyrukları | Yok (salt okunur) | Yakup |
| POST | `/api/simulasyonlar` | Yeni simülasyon başlat (senaryo seçerek) | **API anahtarı** | Rumet |
| GET | `/api/simulasyonlar/{run_id}` | Çalışmanın durumu ve sonucu | Yok | Rumet |

API anahtarı istek başlığında gönderilir: `X-API-Key: ...`

### Örnek: `GET /api/kavsaklar/1/ozet`

```json
{
  "kavsak_id": 1,
  "ad": "Diyarbakır - prototip kavşak",
  "senaryo": "varsayilan",
  "sabit": {"ort_bekleme_sn": 52.1, "ort_yolculuk_sn": 106.6, "gecen_arac": 2120},
  "ai":    {"ort_bekleme_sn": 22.5, "ort_yolculuk_sn": 74.8,  "gecen_arac": 2189},
  "fark_yuzde": {"bekleme": -56.8, "yolculuk": -29.8}
}
```

### Örnek: WebSocket mesajı (her 10 sn)

```json
{
  "zaman_sn": 1830,
  "aktif_faz": "kuzey_guney_yesil",
  "kaynak": "ai",
  "seritler": [
    {"id": "kuzey_0", "kuyruk_arac": 4, "bekleme_sn": 18.0},
    {"id": "dogu_0",  "kuyruk_arac": 9, "bekleme_sn": 41.5}
  ]
}
```

`kaynak` alanı `ai` ya da `sabit_yedek` olur. Panel, fail-safe devreye girdiğinde bunu kırmızı uyarı olarak gösterir.

### AI tarafının backend'e verdiği arayüz

Şuayb `ai/src/servis.py` içinde şu iki fonksiyonu sağlar; backend (Yakup ve Rumet) bunları çağırır:

```python
def ozet_hesapla(senaryo: str) -> dict: ...         # yukarıdaki /ozet JSON'unu döner
def simulasyon_akisi(senaryo: str) -> Iterator[dict]: ...  # her adımda WebSocket mesajını üretir
```

Senaryo adları: `varsayilan`, `sabah_pik`, `aksam_pik`, `gece`.
