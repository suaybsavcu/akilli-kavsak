# security/ — Güvenlik

**Sorumlu:** Rumet · Görevler: [docs/ekip/rumet.md](../docs/ekip/rumet.md)

Trafik ışığı kritik altyapıdır. Bu klasörde:

| Dosya | Durum |
|---|---|
| [`THREAT_MODEL.md`](THREAT_MODEL.md) | ✅ Tehdit modeli (STRIDE), önlemler ve öncelik sırası |
| `FAIL_SAFE.md` | *(yapılacak)* AI devre dışı kalınca sabit programa dönüş kuralları ve testleri |
| `KVKK.md` | *(yapılacak)* Kamera görüntüsü işleme ve saklama kuralları |

Güvenlik açığı bildirimi: repo kökündeki [`SECURITY.md`](../SECURITY.md).

Otomatik kontroller: [`.github/workflows/backend.yml`](../.github/workflows/backend.yml) her PR'da `pytest` ve `pip-audit` çalıştırır.
