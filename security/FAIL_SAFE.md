# Fail-safe kuralları

**Sahibi:** Rumet (kurallar ve testler) + Şuayb (bekçi kodu, `ai/`) · İlgili: [mimari.md](../docs/ekip/mimari.md#altın-kural-fail-safe), [THREAT_MODEL.md](THREAT_MODEL.md) T3 ve T4, issue #13

## Altın kural

AI **hiçbir zaman** ışığı kontrol eden son nokta olmaz. AI ile sinyal arasında, AI'dan **bağımsız** bir bekçi durur. AI cevap vermezse, hatalı ya da anlamsız bir karar üretirse bekçi sistemi **sabit süreli programa** döndürür.

```
  AI ajanı ──(önerilen faz)──▶ BEKÇİ ──(uygulanan faz)──▶ Sinyal / SUMO
                                 │
                                 └── kural dışı / zaman aşımı → sabit program (kaynak: "sabit_yedek")
```

Bekçi basit olmalı. Az kod, makine öğrenmesi yok, yalnızca açık kurallar. Basit kod denetlenebilir ve test edilebilir, AI'ın kendisi öyle değildir.

---

## Kurallar

**Durum:** ✅ kodda var (`ai/src/bekci.py`; K2'yi `all_red.py` ve sumo-rl uygular)

| # | Kural | Değer | Bekçinin tepkisi | Durum |
|---|---|---|---|---|
| K1 | **En az yeşil süresi:** Bir faz bu süre dolmadan değiştirilemez. | 10 sn (`min_green`) | Öneri reddedilir, mevcut faz sürer | ✅ |
| K2 | **Geçiş süresi:** Yeşilden kırmızıya geçişte sarı her zaman tam süre yanar, ardından bütün yönler kırmızı olur. | 3 sn sarı + 1 sn all-red (`ai/src/all_red.py`) | Sarı kısaltılamaz | ✅ |
| K3 | **AI cevap süresi:** AI bu süre içinde karar vermezse ajan cevap vermiyor sayılır. | 15 sn | **Sabit programa geçilir** | ✅ |
| K4 | **Geçerli faz:** Önerilen faz, kavşağın tanımlı fazlarından biri olmalı. Çelişkili yeşil olamaz (iki kesişen yöne aynı anda yeşil). | Kavşağın faz listesi | **Sabit programa geçilir** | ✅ |
| K5 | **En fazla kırmızı süresi:** Hiçbir yön bu süreden uzun kırmızıda kalmaz, AI ne derse desin. Sahte sayım verisine (T3) karşı koruma sağlar. | 120 sn | Bekleyen yön zorla yeşile alınır | ✅ |
| K6 | **Tekrarlayan ihlal:** Kısa sürede çok sayıda kural dışı öneri gelirse ajan güvenilmez sayılır. | 5 dk içinde 3 ihlal | Sabit programa geçilir, AI'a dönüş için insan onayı gerekir | ✅ |
| K7 | **AI'a geri dönüş:** Sabit programa geçildikten sonra AI'a hemen dönülmez. | 5 dk boyunca sorunsuz öneri | Otomatik dönüş (K6 dışındaki durumlarda) | ✅ |
| K8 | **Her geçiş kayıt altında:** Sabit programa giriş ve çıkış, nedeniyle birlikte loglanır. Panel bunu kırmızı uyarı olarak gösterir. | WebSocket'te `kaynak: "sabit_yedek"` | Log + uyarı | ✅ |

### Sabit program nedir?

Bugün SUMO'nun varsayılan sabit süreli programıdır (yönlere eşit süre), yani kıyasta "sabit ışık" olarak kullanılan program. Sahada (Faz 5) bu, belediyenin o kavşakta zaten çalışan programı olur. Bekçi yeni bir program **icat etmez**, bilinen ve onaylı programa döner.

### Neden bunlar yetmez? (Katmanlı savunma)

Bekçi yazılımdır ve yazılımın da hatası olabilir. Sahada en alt katmanda **donanım çatışma monitörü** (conflict monitor) bulunmalıdır. Bu donanım, yazılım ne derse desin kesişen yönlerin aynı anda yeşil yanmasını fiziksel olarak engeller. Bu konu belediyeyle konuşulacak (THREAT_MODEL T4).

---

## Arayüz

```python
# ai/src/bekci.py
bekci = Bekci()   # her simülasyon için bir tane; geçmişi hatırlar (K5-K7)
faz, kaynak = bekci.denetle(onerilen_faz, simdiki_faz, fazda_gecen_sn, ai_cevap_sn, zaman_sn)
bekci.insan_onayi()   # K6 kilidini açar, yalnızca bir insan çağırmalı
```

`kaynak`, `"ai"` ya da `"sabit_yedek"` olur. `simulasyon_akisi()` her kararı bekçiden geçirir ve `kaynak` değerini WebSocket mesajına yazar.

## İnsan onayı (K6)

Bekçi kilitlenince canlı yayın sabit programda kalır. Simülasyon baştan başlasa ya da bütün izleyiciler ayrılsa bile kilit açılmaz. Nedenini inceleyen kişi kilidi şöyle açar:

```bash
curl $U/api/kavsaklar/1/bekci                              # {"kilitli": true}
curl -X POST $U/api/kavsaklar/1/bekci/onay -H "X-API-Key: $A"   # 202
```

Kilitlenme, onay (kim, hangi IP) ve kilidin açılması denetim loguna yazılır. Kilit yoksa onay `409` alır; yoksa K7'deki 5 dakikalık bekleme atlatılabilirdi.

## Bilinen eksikler

- K6 kilidi bellekte durur: backend yeniden başlatılırsa açılır. Sahada kalıcı saklanmalı.
- Tek tür API anahtarı var: simülasyon başlatabilen herkes insan onayı da verebilir. Sahada ayrı yetki olmalı (THREAT_MODEL T1).

## Test planı (issue #13)

Testler bekçiyi **dışarıdan** çağırır ve her PR'da CI'da çalışır: `backend/tests/test_bekci.py` (kurallar) ve `backend/tests/test_fail_safe_akisi.py` (simülasyona bağlantı, K8). İkisi de SUMO istemez. T-K2'de yalnızca sumo-rl'ye verilen sarı süresi denetlenir.

| Test | Girdi | Beklenen |
|---|---|---|
| T-K1 | Yeşil 6 sn'deyken faz değişimi öneriliyor | Mevcut faz sürüyor, `kaynak: "ai"` (öneri yok sayıldı) |
| T-K1b | Yeşil 10 sn'deyken faz değişimi öneriliyor | Öneri uygulanıyor |
| T-K2 | Sarı 1 sn'deyken başka bir faz öneriliyor | Sarı tam 3 sn yanıyor |
| T-K3 | `ai_cevap_suresi_sn = 16` | `kaynak: "sabit_yedek"` |
| T-K4 | Tanımsız faz adı (`"herkes_yesil"`), boş değer, `None` | `kaynak: "sabit_yedek"` |
| T-K5 | Bir yön 130 sn kırmızıda ve AI hâlâ başka yönü öneriyor | O yön yeşile alınıyor |
| T-K6 | 3 kural dışı öneri art arda geliyor | Sabit programa geçiliyor ve AI'a otomatik dönülmüyor |
| T-K8 | Simülasyonda AI devre dışı bırakılıyor | WebSocket akışında `kaynak: "sabit_yedek"` görünüyor, olay loglanıyor |
| T-çökme | Bekçi'ye beklenmedik bir tip geliyor (string yerine sayı) | Sistem çökmüyor, `sabit_yedek` dönüyor (**fail-closed**) |

> **Fail-closed:** Bekçinin kendisi hata verirse bile sonuç her zaman sabit programdır, asla "AI ne derse o" değildir.
