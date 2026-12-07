# Kripto Sinyal

Kripto paralar için teknik analiz tabanlı al/sat sinyalleri üreten, telefonda uygulama gibi çalışan (PWA) bir web uygulaması.

- Canlı veri: Binance herkese açık piyasa API'si (anahtar gerekmez), Korku & Açgözlülük endeksi (alternative.me), CoinGecko, Binance vadeli fonlama oranları.
- 10 teknik etken + piyasa duyarlılığı → −100…+100 puan; yalnız kapanmış mumlar kullanılır.
- ATR tabanlı stop (en az 1,5 ATR), 3 hedef, komisyon dahil risk yüzdesine göre pozisyon büyüklüğü.
- İşlem filtresi: yalnız ana trend (EMA200) ve üst zaman dilimi yönünde, komisyon riskin %15'inden azsa işlem planı verilir. 15 dk ve 1 saatlik periyotta işlem planı verilmez (18 coinlik geçmiş testte komisyon sonrası zarar ettirdi). Varsayılan periyot 4 saat.
- Her coin ve periyot için komisyon ve kayma dahil geriye dönük test.
- Panel sekmesi: tüm verileri tek ekranda toplayan neon komuta paneli (katmanlar, hedefli mum grafiği, ısı haritası, geri test, tarama akışı).

Kurulum gerekmez: dosyalar herhangi bir statik sunucudan (ör. GitHub Pages) yayınlanır. Telefonda adresi açıp "Ana ekrana ekle" ile uygulama olarak kullanılır.

**Yatırım tavsiyesi değildir.** Sinyaller teknik göstergelerin istatistiksel özetidir; geçmiş performans geleceği garanti etmez.
