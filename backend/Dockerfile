# Backend imaji (FastAPI). Calistirma: kokte `docker compose up --build`
#
# Guvenlik kararlari:
# - Taban imaj etiketle degil icerik ozetiyle (digest) sabit: etiket baska imaja tasinabilir.
#   Dependabot (docker) gunceller.
# - Gizli degerler (.env) imaja GIRMEZ (.dockerignore); calisirken ortam degiskeni olarak verilir.
# - Konteyner root olmayan `app` kullanicisiyla calisir. Kod dosyalari root'a ait ve salt okunur:
#   uygulama ele gecirilse bile kendi kodunu degistiremez. Yalnizca logs/ ve veri/ yazilabilir.
# - Simulasyon su an SAHTE veriyle calisir: imajda SUMO ve AI paketleri yok (bkz. backend/README.md).
FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN groupadd --system app \
 && useradd --system --gid app --no-create-home --shell /usr/sbin/nologin app

# Once yalnizca bagimliliklar: kod degisince bu katman onbellekten gelir, build hizli olur.
# requirements.lock: dolayli paketler dahil hepsi sabit surum ve ozetle. Indirilen dosya ozete
# uymazsa kurulum durur. only-binary: kurulum sirasinda paketin kendi betigi (setup.py) calismaz.
COPY requirements.lock .
RUN pip install --require-hashes --only-binary :all: -r requirements.lock

COPY . .
RUN mkdir -p logs veri && chown app:app logs veri

USER app

EXPOSE 8000

# Konteyner "ayakta mi?" kontrolu. Docker ve compose bunu kullanir.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"

# --ws-max-size: canli yayin izleyicisi mesaj gondermez. uvicorn varsayilani 16 MB kabul eder;
# 1 KB ustu mesajda baglanti kapanir (1009), bellek sisirilemez.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--ws-max-size", "1024"]
