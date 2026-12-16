# Git rehberi (sıfırdan)

Bu projede herkes Git ile çalışır. Dosyalar WhatsApp'tan, USB'den ya da GitHub sitesine sürükle-bırak yoluyla paylaşılmaz.
Bu rehber sırayla takip edilirse ilk gün 20 dakikada hazır olursun.

---

## 1. Bir kere yapılacaklar

### Git'i kur
- **Windows:** https://git-scm.com/download/win → indir, hep "Next" de.
- **Mac:** Terminal'e `git --version` yaz, kurmayı önerirse kabul et.

### Kendini tanıt
Terminali (Windows'ta **Git Bash**) aç:

```bash
git config --global user.name "Adın Soyadın"
git config --global user.email "github-e-postan@ornek.com"
```

E-posta, GitHub hesabındaki e-postayla aynı olmalı. Yoksa commit'lerin profilinde görünmez.

### Davetini kabul et
GitHub'dan gelen "invited you to collaborate" e-postasındaki **Accept invitation** düğmesine bas.

### Repoyu bilgisayarına indir

```bash
cd Desktop
git clone https://github.com/suaybsavcu/akilli-kavsak.git
cd akilli-kavsak
```

İlk `push`'ta GitHub giriş penceresi açılır. Tarayıcıdan giriş yapman yeterli.

> Repo ileride Happy Hacking Space'e taşınırsa eski adres otomatik yönlenir. Yine de taşındıktan sonra bir kere şunu çalıştır:
> `git remote set-url origin https://github.com/HappyHackingSpace/akilli-kavsak.git`

> **Kolay yol:** VS Code kullanıyorsan sol menüdeki **Source Control** ikonuyla aşağıdaki her şeyi tıklayarak da yapabilirsin. Komutları bilmek yine de işine yarar.

---

## 2. Her iş için döngü

Her yeni görevde aynı 6 adım:

```bash
# 1) En güncel hali al
git checkout main
git pull

# 2) Kendi dalını aç (isim/ne-yapiyorsun)
git checkout -b atacan/kiyas-sayfasi

# 3) Kodunu yaz ... sonra neyin değiştiğine bak
git status

# 4) Kaydet (commit)
git add .
git commit -m "frontend: kıyas sayfası iskeleti"

# 5) GitHub'a gönder
git push -u origin atacan/kiyas-sayfasi

# 6) GitHub'da çıkan sarı kutudaki "Compare & pull request" düğmesine bas
```

PR açarken açıklama şablonu otomatik gelir, doldur. Şuayb ya da klasörün sahibi onaylayınca **Merge** edilir.

Aynı dalda çalışmaya devam ediyorsan 3-4-5. adımları tekrarla. İkinci `push`'ta sadece `git push` yazman yeterli.

---

## 3. Dal adları

| Kişi | Örnek |
|---|---|
| Şuayb | `suayb/servis-py` |
| Yakup | `yakup/ozet-ucu` |
| Atacan | `atacan/kiyas-sayfasi` |
| Rumet | `rumet/api-anahtari` |

## 4. Commit mesajı

Başına klasörü yaz, sonra ne yaptığını kısaca:
- `backend: /health ucu eklendi`
- `frontend: canlı kavşak sayfasına uyarı bandı`
- `security: SECURITY.md eklendi`

"düzeltme", "son hali", "asdf" gibi mesajlar yazma.

---

## 5. Sık karşılaşılan durumlar

**"Your branch is behind" / başkası `main`'i değiştirdi:**
```bash
git checkout main
git pull
git checkout benim-dalim
git merge main
```

**Çakışma (conflict) çıktı:**
Dosyada `<<<<<<<` ve `>>>>>>>` işaretleri görünür. Hangi satırlar kalacaksa onları bırak, işaretleri sil, sonra:
```bash
git add .
git commit -m "main ile birleştirildi"
```
Emin değilsen dur, gruba yaz. Başkasının kodunu silmek, çakışmadan daha kötüdür.

**Son commit'i yanlış yaptım (henüz push etmedim):**
```bash
git reset --soft HEAD~1
```
Değişikliklerin silinmez, sadece commit geri alınır.

**Bir dosyadaki değişikliği çöpe at:**
```bash
git restore dosya_adi.py
```

---

## 6. PR incelemesi (herkes yapar)

Başkasının PR'ı sana atanırsa:
1. GitHub'da PR'ı aç → **Files changed** sekmesi
2. Anlamadığın satırın yanındaki **+** ile yorum bırak
3. Sağ üstte **Review changes** → `Approve` (onay) ya da `Request changes` (düzeltme iste)

Kendi PR'ına yorum gelirse: düzeltmeyi aynı dalda yap, `git push` et. PR kendiliğinden güncellenir, yeni PR açma.

---

## 7. Yapma listesi

- ❌ `main`'e doğrudan push
- ❌ `git push --force` (başkasının işini silebilir)
- ❌ Şifre, API anahtarı, `.env` dosyası commit etmek
- ❌ Büyük video / veri setini repoya koymak (link ver)
- ❌ Başkasının klasöründe habersiz değişiklik

---

## 8. Kopya kâğıdı

| Ne yapmak istiyorum? | Komut |
|---|---|
| Ne değişti? | `git status` |
| Satır satır ne değişti? | `git diff` |
| Hangi daldayım? | `git branch` |
| Geçmişe bak | `git log --oneline -10` |
| Başka dala geç | `git checkout dal-adi` |
| Yarım işi kenara koy | `git stash` → geri al: `git stash pop` |
| Uzak dalları güncelle | `git fetch` |

Takıldığında: önce `git status` yaz, çıktının ekran görüntüsünü gruba at.
