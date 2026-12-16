# Repoyu Happy Hacking Space'e taşıma

Hedef: `suaybsavcu/akilli-kavsak` → `HappyHackingSpace/akilli-kavsak`

Taşımayı repo sahibi (Şuayb) yapar. Happy Hacking Space organizasyonunda repo oluşturma yetkisi olmalı (organizasyon yöneticisi olduğu için var).

## 1. Taşı

1. `github.com/suaybsavcu/akilli-kavsak` → **Settings**
2. **General** sayfasının en altı → **Danger Zone** → **Transfer ownership**
3. **Select one of my organizations** → `HappyHackingSpace`
4. Repo adını (`akilli-kavsak`) yazıp onayla

Ne olur:
- Kod, geçmiş, issue'lar, yıldızlar taşınır.
- Eski adres (`github.com/suaybsavcu/akilli-kavsak`) otomatik yeni adrese yönlenir.
- Şuayb'ın katkıları profil grafiğinde kalır.

## 2. Tanıtım sitesini yeniden aç

GitHub Pages adresi **yönlenmez**, değişir:

- Eski: `https://suaybsavcu.github.io/akilli-kavsak/`
- Yeni: `https://happyhackingspace.github.io/akilli-kavsak/`

1. Yeni repoda **Settings → Pages**
2. **Source:** `Deploy from a branch` → **Branch:** `main`, klasör `/docs` → **Save**
3. Linkleri yeni adrese çevir:
   - `README.md` → "Tanıtım sitesi" satırı
   - `docs/index.html` → `github.com/suaybsavcu/akilli-kavsak` geçen iki link (GitHub ve "Kodu incele" butonu)

## 3. Ekibi kur

1. `github.com/HappyHackingSpace` → **Teams** → **New team** → ad: `akilli-kavsak`
2. Üyeleri ekle: Şuayb, Yakup, Atacan, Rumet (organizasyonda değillerse önce **People → Invite member**)
3. Takım sayfası → **Repositories** → `akilli-kavsak` ekle → yetki: **Write**
4. Şuayb'a repo üzerinde **Maintain** (ya da Admin)

## 4. `main` dalını koru

Repo → **Settings → Branches → Add branch ruleset** (`main` için):
- [x] Require a pull request before merging, en az **1 onay**
- [x] Require review from Code Owners (`.github/CODEOWNERS` dosyası hazır)
- [x] Block force pushes

## 5. CODEOWNERS'ı tamamla

`.github/CODEOWNERS` içinde Yakup ve Atacan satırları yorum satırı halinde. GitHub kullanıcı adları öğrenilince `#` kaldırılıp adlar yazılır.

## 6. Herkes kendi bilgisayarında

```bash
git remote set-url origin https://github.com/HappyHackingSpace/akilli-kavsak.git
```

(Eski adres de yönlendiği için şart değil, ama karışıklığı önler.)

## 7. Portföy için

Şuayb profilinde repoyu sabitlemeye devam edebilir: profil → **Customize your pins** → katkı yaptığın organizasyon repoları da listelenir.
