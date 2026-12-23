# Ya Gerçek Olsaydı? – bölüm üretim rehberi
Dikey 1080x1920, 30 fps, 30-45 sn, H.264 + AAC, 100 MB altı. Her bölüm "Ya ... olsaydı?" sorusudur.
- Yapı: ilk karede en çarpıcı görüntü ve büyük soru; bugünkü durum; 3-4 adımda büyüyen sonuç; sürpriz final; yorum sorusu.
- Her bölümün görüntüsü, sahnesi ve hikâyesi yeni çizilir. Şablon tekrarı yok (YouTube "inauthentic content" kuralı).
- Bilgiler hesaplanır veya güvenilir kaynaktan doğrulanır. Sağlık, siyaset, finans, gerçek kişi, marka, telifli karakter yok.
- Yazı: Poppins Bold, beyaz + sarı (255,214,74), koyu kontur; y=1300-1520 arası. Üst 190 px, alt 380 px, sağ 120 px boş.
- Ses: seslendirme.py, Supertonic 3, ses no 9: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 . pip install sherpa-onnx. Müzik numpy ile üretilir, konuşmada kısılır, -14 LUFS. Açıklamada seslendirmenin yapay olduğu yazılır.
- Görüntü (kanal sahibinin isteği, 24 Aralık 2026): çizim/animasyon görünümü OLMASIN, fotoğraf gerçekliğinde olsun. Kaynak 1: images-api.nasa.gov / images-assets.nasa.gov (ağ izni varsa gerçek video). Kaynak 2 (her zaman açık): https://github.com/nasa/NASA-3D-Resources 'Images and Textures' klasörü, telifsiz gerçek fotoğraflar; sparse-checkout ile al.
- Çekilemeyen sahneler gerçek fotoğraf dokuları ve fizik tabanlı ışık/su/parçacık ile fotogerçekçi kurulur. Örnek kalite: videolar/001-...-v2.mp4 ve uretim/001/ (sea.c gece denizi, sp.py uzay ve parçalanma, mk.py kurgu). Videoda 'Kurgu senaryo' yazısı bulunur.
- 001 sahneleri aynen tekrar kullanılmaz; yöntemler geliştirilebilir.
