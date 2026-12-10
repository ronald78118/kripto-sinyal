# Bot kurulumu (Bybit demo, Hetzner sunucu)

## Hangi bot?

| Bot | Klasör | Grafik | Geri test (komisyon dahil) | Öneri |
|---|---|---|---|---|
| Kırılım botu (`kirilim_bot.py`, şu an çalışan) | sunucuda `/root/bybit-smc-bot` | 15 dk | işlem başı **−0.16R**, 24 coinin 22'si zararda | **Durdur** |
| Trend botu | `trend-bot/` | 4 saat | işlem başı **+0.12R**, 18 coinin 14'ü kârlı | **Demoda çalıştır** |
| SMC botu (FVG + OB + Fib) | `smc-bot/` | 30 dk | işlem başı **+0.03R** (başa baş) | İstersen ayrı bir demo hesapta dene |

İki botu **aynı hesapta birlikte çalıştırma**. Aynı coinde ikisi de işlem açarsa pozisyonlar birleşir ve botlar birbirinin işlemini yönetmeye kalkar.

Her iki bot da `.env` dosyasında `BYBIT_DEMO=false` yazmadıkça **demo** hesapta çalışır. En az 4 hafta demoda izlemeden gerçek paraya geçme.

## 1. Eski botu durdur

```bash
ssh root@204.168.220.169
systemctl stop trendbot
systemctl disable trendbot
```

## 2. Dosyaları sunucuya kopyala

Bilgisayarında, GitHub'daki `ccr-f10e5b36-e6l6q0` dalından `trend-bot` klasörünü indir. Sonra PowerShell'de:

```powershell
scp trend-bot\trend_engine.py trend-bot\trend_bot.py root@204.168.220.169:/root/trend-bot/
```

Klasör yoksa önce sunucuda `mkdir /root/trend-bot` çalıştır.

## 3. Ayar dosyası ve test

Mevcut API anahtarları ve Python ortamı aynen kullanılır:

```bash
cd /root/trend-bot
cp /root/bybit-smc-bot/.env .env
chmod 600 .env
/root/bybit-smc-bot/.venv/bin/python trend_bot.py --check
```

Çıktıda `Mod: DEMO` ve bakiye görünmeli. Görünmüyorsa durup bana hata mesajını gönder.

## 4. Servis olarak başlat

```bash
cat > /etc/systemd/system/trend4h.service <<'EOF'
[Unit]
Description=Trend botu 4 saat (Bybit demo)
After=network-online.target
Wants=network-online.target

[Service]
WorkingDirectory=/root/trend-bot
ExecStart=/root/bybit-smc-bot/.venv/bin/python trend_bot.py
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now trend4h
journalctl -u trend4h -n 20 --no-pager
```

Logda `Trend botu basladi - DEMO` ve `Tarama bitti` satırları görünmeli.

## Bilmen gerekenler

- **İşlem sıklığı:** Bot 4 saatte bir tarar (TR saatiyle 03:00, 07:00, 11:00, 15:00, 19:00, 23:00). Haftada birkaç işlem açar. Sık işlem yapmaması normaldir.
- **Kazanma oranı yaklaşık %38.** Art arda 4–5 stop olması beklenen bir durum. Kâr, 2R hedefe ulaşan işlemlerden gelir.
- **Risk:** İşlem başı en fazla ~100 USDT (komisyon dahil), aynı anda en fazla 3 pozisyon.
- **Taranmayan kontratlar:** Altın, gümüş ve hisse kontratları (XAUT, PAXG, NVDA vb.) taranmaz.
- **Logları izlemek:** `journalctl -u trend4h -f`
- **Durdurmak:** `systemctl stop trend4h`
- **Eski bota dönmek:** `systemctl stop trend4h && systemctl enable --now trendbot`

## SMC botunu ayrı bir demo hesapta denemek istersen

`smc-bot/smc_strategy.py` ve `smc-bot/smc_bot.py` dosyalarını `/root/smc-bot/` klasörüne kopyala. Kendi API anahtarlarınla bir `.env` oluştur, `smc_bot.py --check` ile test et. Servisi yukarıdaki gibi kur, yalnızca adları değiştir: `smc30.service`, `smc_bot.py`.
