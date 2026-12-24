# 002 – Ya Güneş sönseydi?
Görüntü kaynakları (hepsi NASA, kamu malı):
- Ay fotoğrafı, Jüpiter / Europa haritaları, Tycho yıldız haritası: github.com/nasa/NASA-3D-Resources (jpg dosyaları, sparse-checkout). Ortam değişkeni: NASA=.../Images and Textures/
- Dünya (Blue Marble), bulut, gece ışıkları, topografya, su maskesi: npm paketi `earth-visualization` 1.1.0, dist/textures (NASA görüntüleri). Adlar: renk.jpg (earth_color), clouds.jpg, night.jpg (nightlights), spec.jpg (specular), topo.png. Ortam değişkeni: VERI=klasör/
Hesapla üretilen: Güneş yüzeyi (gezegen.py), donmuş deniz ve kar (yer.py, numba), buz tutan Dünya, müzik (muzik.py).
Sıra: seslendirme.py (süre 43) -> muzik.py -> isle.sh KLASOR (2 çekirdekte ~30 dk) -> ffmpeg ile ses birleştirme (-14 LUFS).
Bilgi: 1 AU / c = 499 sn; -18 °C (1 hafta), -73 °C (1 yıl), derin okyanusun yüz binlerce yıl sıvı kalması: Popular Science 2013. Jüpiter ışığı: Güneş-Jüpiter ~43 dk + Jüpiter-Dünya 35-52 dk - 8 dk = 70-87 dk.
