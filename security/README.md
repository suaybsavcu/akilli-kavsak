# security/ — Güvenlik

**Sorumlu:** Rumet · Görevler: [docs/ekip/rumet.md](../docs/ekip/rumet.md)

Trafik ışığı kritik altyapıdır. Bu klasörde:

| Dosya | Durum |
|---|---|
| [`THREAT_MODEL.md`](THREAT_MODEL.md) | ✅ Tehdit modeli (STRIDE), önlemler ve öncelik sırası |
| [`MANUEL_TEST.md`](MANUEL_TEST.md) | ✅ Elle güvenlik testi kontrol listesi (yeni uçta ve pilottan önce) |
| [`FAIL_SAFE.md`](FAIL_SAFE.md) | ✅ Kurallar, önerilen bekçi arayüzü ve test planı. Testler bekçi kodunu bekliyor (#13) |
| [`KVKK.md`](KVKK.md) | ✅ Kişisel veri envanteri, veri en aza indirme kuralları, saklama süreleri, pilot öncesi liste |
| [`SUNUCU.md`](SUNUCU.md) | ✅ Sunucuya kurulum: HTTPS, ters vekil, istemci IP'si |

Güvenlik açığı bildirimi: repo kökündeki [`SECURITY.md`](../SECURITY.md).

Otomatik kontroller (her PR'da):

| İş akışı | Ne yapar |
|---|---|
| [`backend.yml`](../.github/workflows/backend.yml) | `pytest` + `pip-audit` |
| [`frontend.yml`](../.github/workflows/frontend.yml) | `npm audit` + lint + build |
| [`codeql.yml`](../.github/workflows/codeql.yml) | CodeQL statik analiz (ayrıca haftalık) |
| [`gitleaks.yml`](../.github/workflows/gitleaks.yml) | Tüm Git geçmişinde gizli bilgi taraması |

Dependabot ([`dependabot.yml`](../.github/dependabot.yml)): pip, npm, Actions ve Docker imajlarını haftalık günceller.
