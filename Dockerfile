FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg \
    fonts-liberation \
    fonts-dejavu-core \
    wget \
    curl \
    gnupg \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Node.js — Remotion ile sahnelere gerçek animasyon (bayrak, yürüyüş, ateş vb.)
# render etmek için. Kurulmazsa/başarısız olursa sistem otomatik olarak
# statik PIL illüstrasyonuna düşer (remotion_bridge.py), yani bu adım
# prodüksiyonu asla durdurmaz.
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN wget -O /usr/local/bin/yt-dlp https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp \
    && chmod +x /usr/local/bin/yt-dlp

RUN mkdir -p /app/font \
    && wget -O /app/font/Montserrat-Bold.ttf \
       "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-Bold.ttf" \
    && wget -O /app/font/Montserrat-ExtraBold.ttf \
       "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-ExtraBold.ttf"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Remotion bağımlılıkları + headless Chrome'u build zamanında indir
# (runtime'da ilk render'ı yavaşlatmasın / ağ erişimine bağımlı kalmasın diye).
# Bu adım başarısız olsa bile build durmaz — remotion_bridge.py kurulumun
# eksik olduğunu algılayıp otomatik olarak PIL illüstrasyonuna düşer.
RUN cd remotion && (npm ci && node ensure_browser.js || echo "⚠ Remotion kurulamadı, PIL illüstrasyonuna düşülecek")

RUN mkdir -p output/tarih output/notesofhistory data music_cache

EXPOSE 5051
CMD ["python", "dashboard_server.py"]
