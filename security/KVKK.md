# Kişisel veri (KVKK) kuralları

**Sahibi:** Rumet · İlgili: [THREAT_MODEL.md](THREAT_MODEL.md) T9

> Bu belge ekibin **teknik kurallarıdır**, hukuki görüş değildir. Belediye pilotundan (Faz 5) önce belediyenin KVKK sorumlusu ya da bir hukukçu tarafından gözden geçirilmelidir.

6698 sayılı Kişisel Verilerin Korunması Kanunu (KVKK), kimliği belirli ya da belirlenebilir bir kişiye ait her bilgiyi kişisel veri sayar. Projemiz için bunun anlamı şu:

## 1. Hangi kişisel verilere dokunuyoruz?

| Veri | Nerede | Ne zamandan beri | Kişisel veri mi? |
|---|---|---|---|
| **IP adresi** | Denetim logu (`backend/logs/denetim.log`) | Bugün | **Evet.** Bir kişiyle ilişkilendirilebilir. |
| **API anahtarı parmak izi** (`anahtar_id`) | Denetim logu | Bugün | Anahtar bir kişiye verildiyse **evet** |
| **Panelde girilen API anahtarı** | Tarayıcıda, yalnızca sayfa açıkken bellekte | Bugün | Kişisel veri değil ama **gizli.** Kaydedilmez, sayfa kapanınca silinir. |
| **Dil seçimi** (`tr` / `en`) | Tarayıcıda, `localStorage` | Bugün | **Hayır.** Panel çerez kullanmaz ve başka bir şey saklamaz. |
| **Kamera görüntüsü** | Kamera → sayım (YOLO) | Faz 4 | **Evet.** Yüz, beden, araç. |
| **Plaka** | Görüntüde | Faz 4 | **Evet.** Araç sahibine ulaştırır. |
| **Araç sayıları ve kuyruk uzunlukları** | AI girdisi, WebSocket, panel | Bugün (simülasyon) | **Hayır.** Toplu ve anonim. Kişiye geri gidilemeyecek şekilde kalmalı. |

## 2. Temel ilke: veriyi en aza indir

AI'ın ihtiyacı olan tek şey **şerit başına kaç araç olduğu ve ne kadar beklediği**. Kimin geçtiği, hangi araç olduğu ve plakası gerekmiyor. Bu yüzden aşağıdaki kurallar geçerli:

| # | Kural | Neden |
|---|---|---|
| V1 | **Görüntü cihazda işlenir.** Kameradan yalnızca sayılar çıkar (şerit, araç sayısı, zaman). Ham görüntü ağa, sunucuya, buluta gönderilmez. | Sızıntı riskinin en büyük kaynağı ortadan kalkar |
| V2 | **Varsayılan olarak görüntü saklanmaz.** Sayım yapıldıktan sonra kare bellekten silinir. | Saklanmayan veri sızmaz |
| V3 | Görüntü **mutlaka** saklanacaksa (örneğin model eğitimi için örnek): yüzler ve plakalar **saklamadan önce** bulanıklaştırılır, en fazla **30 gün** tutulur, erişim kaydı tutulur. | Bulanıklaştırma kodunu Şuayb yazacak |
| V4 | **Plaka okunmaz (OCR yapılmaz)** ve araç takibi yapılmaz. Bir aracı kavşaktan kavşağa izlemek **kapsam dışıdır.** | Amaçla sınırlılık: proje trafik ışığı için, kişi takibi için değil |
| V5 | **Eğitim verisi** için açık veri setleri ya da bulanıklaştırılmış görüntü kullanılır. Ham saha görüntüsü repoya ya da paylaşılan sürücüye konmaz. | Repo herkese açık |

## 3. Saklama süreleri

| Veri | Süre | Nasıl silinir |
|---|---|---|
| Denetim logu (IP içerir) | **90 gün** 🟡 öneri (`DENETIM_SAKLAMA_GUN`) | Otomatik: log günlük ayrılır, süresi dolan dosya silinir (`denetim.py`) |
| Uygulama logları (`docker logs`) | 3 × 10 MB (compose ayarı) | Docker otomatik siler |
| Simülasyon kayıtları (`run_id`) | Sunucu yeniden başlayana kadar (bellekte) | Otomatik |
| Kamera görüntüsü | **Saklanmaz** (V2). İstisna V3: 30 gün | Otomatik silme işi |
| Bulanıklaştırılmış eğitim örnekleri | Eğitim bitene kadar, en fazla 1 yıl | Elle, kayıt altına alınarak |

Süresi dolan veri **silinir ya da anonim hâle getirilir**. "Belki lazım olur" diye tutulmaz.

## 4. Teknik güvenlik tedbirleri (bugün olanlar)

- Loglar repoya girmez (`.gitignore`: `backend/logs/`).
- Denetim loguna anahtarın kendisi yazılmaz, yalnızca parmak izi yazılır.
- Sunucu portları yalnızca `127.0.0.1`'e açık. Sahada HTTPS zorunlu olacak (THREAT_MODEL T1).
- Repo geçmişinde gizli bilgi taraması yapılıyor (gitleaks).
- Kişisel veri içeren hiçbir şey herkese açık issue'ya, PR'a ya da sohbet grubuna yapıştırılmaz. Log paylaşılacaksa önce IP adresleri maskelenir.

## 5. Belediye pilotu (Faz 5) öncesi yapılacaklar

Pilotta kameralar belediyenin olacak. Bu durumda **veri sorumlusu büyük olasılıkla belediye**, projemiz ise onun adına veri işleyen olur. Bu rollerin hukukçuyla netleştirilmesi gerekir.

- [ ] Veri sorumlusu ve veri işleyen rolleri yazılı olarak belirlensin.
- [ ] Kavşakta **aydınlatma**: kamera bulunduğunu ve amacını bildiren tabela ve metin (belediyenin sorumluluğu).
- [ ] Kişisel verinin hangi hukuki sebebe dayanarak işlendiği belirlensin (belediye hukukçusu).
- [ ] Verinin **yurt dışına** gidip gitmediği kontrol edilsin: bulut sunucu, yurt dışındaki bir hizmet. Gidiyorsa ayrı kurallar uygulanır.
- [ ] V1-V5 kurallarının sahadaki cihazda uygulandığı test edilsin (`MANUEL_TEST.md`'ye bölüm eklenecek).
- [ ] Bir veri ihlali olursa: kime, ne kadar sürede haber verileceği yazılsın (belediyeyle birlikte).

## 6. Bir şeyden emin değilsen

Kişisel veri içerebilecek yeni bir özellik eklemeden önce (yeni log alanı, görüntü kaydı, konum verisi) bu belgeye bak. Burada cevabı yoksa önce ekibe sor, sonra kodu yaz.
