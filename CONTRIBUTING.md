# Katkı kuralları

Git'e yeni misin? Önce [docs/ekip/git-rehberi.md](docs/ekip/git-rehberi.md).

## Akış

1. İşi bir **issue** olarak aç (şablon hazır), kendine ata.
2. Dal aç: `isim/kisa-aciklama` → örnek `atacan/kiyas-sayfasi`
3. Küçük ve anlamlı commit'ler. Mesaj Türkçe olabilir: `backend: /ozet ucu eklendi`
4. **PR** aç, ilgili issue'yu bağla (`Closes #12`). `main`'e doğrudan push yok.
5. En az 1 onay. Kendi klasörün dışına dokunduysan o klasörün sahibi de onaylar (`.github/CODEOWNERS`).

## Klasör sahipleri

| Klasör | Sahip |
|---|---|
| `ai/` | Yalnızca Şuayb |
| `backend/` | Yakup + Rumet + Atacan (bkz. [docs/ekip/gorevler.md](docs/ekip/gorevler.md)) |
| `frontend/` | Atacan |
| `security/` | Rumet |
| `docs/` | Herkes (ekip dokümanları), site için Atacan |

## Kurallar

- Şifre, API anahtarı, token **asla** repoya girmez. `.env` dosyaları `.gitignore`'da; repoya yalnızca `.env.example` konur.
- Python kodu `.py` dosyalarında; notebook yalnızca deneme için, ana akışa girmez.
- API biçimi değişecekse önce [docs/ekip/mimari.md](docs/ekip/mimari.md) güncellenir.
- Büyük veri ve video dosyaları repoya konmaz; link verilir.
