# Güvenlik politikası

Akıllı Kavşak, trafik ışıklarını kontrol etmeyi hedefleyen bir projedir. Trafik ışıkları **kritik altyapıdır**, bu yüzden güvenlik açığı bildirimlerini ciddiye alıyoruz.

## Açık bildirme

**Güvenlik açıklarını herkese açık issue olarak açmayın.**

Bunun yerine GitHub'ın gizli bildirim özelliğini kullanın: repo sayfası → **Security** → **Report a vulnerability**.

Bildirimde şunlar olsun:

- Açığın kısa tarifi ve etkisi (ne yapılabiliyor?)
- Tekrar üretme adımları
- Etkilenen dosya, uç (endpoint) ya da sürüm
- Biliyorsanız önerilen çözüm

## Ne zaman cevap alırsınız?

Bu bir gönüllü topluluk projesidir (Happy Hacking Space). Hedeflerimiz:

| Adım | Süre |
|---|---|
| Bildirimin alındığının teyidi | 7 gün içinde |
| İlk değerlendirme | 14 gün içinde |
| Düzeltme ya da yol haritası | Önem derecesine göre |

Düzeltme yayımlanana kadar açığı kamuya duyurmamanızı rica ederiz. İsterseniz düzeltme notunda adınızla teşekkür ederiz.

## Kapsam

| Kapsamda | Kapsam dışı |
|---|---|
| `backend/` API'si: kimlik doğrulama, yetki, girdi doğrulama | Kendi kurduğunuz ortamdaki yanlış yapılandırma |
| `ai/` çıktılarının fail-safe kurallarını aşması | Sosyal mühendislik, fiziksel saldırı |
| Repoya sızmış gizli değerler (anahtar, şifre, token) | Hizmet engelleme (DoS) testleri. Bunları canlı sisteme **yapmayın** |
| Bağımlılıklardaki bilinen açıklar | |

## Desteklenen sürümler

Proje henüz prototip aşamasında. Yalnızca `main` dalı desteklenir.

## Güvenlik sorumlusu

[@rumetsasmaz](https://github.com/rumetsasmaz). Tehdit modeli ve kurallar için [`security/`](security/) klasörüne bakın.
