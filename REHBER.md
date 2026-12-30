# Ya Gerçek Olsaydı? – bölüm üretim rehberi
Dikey 1080x1920, 30 fps, 30-45 sn, H.264 + AAC, 100 MB altı. Her bölüm "Ya ... olsaydı?" sorusudur.
- Yapı: ilk karede en çarpıcı görüntü ve büyük soru; bugünkü durum; 3-4 adımda büyüyen sonuç; sürpriz final; yorum sorusu.
- Her bölümün görüntüsü, sahnesi ve hikâyesi yeni çizilir. Şablon tekrarı yok (YouTube "inauthentic content" kuralı).
- Bilgiler hesaplanır veya güvenilir kaynaktan doğrulanır. Sağlık, siyaset, finans, gerçek kişi, marka, telifli karakter yok.
- Yazı (yalnız 001-002; yeni bölümlerde aşağıdaki sinematik tarz geçerli): Poppins Bold, beyaz + sarı (255,214,74), koyu kontur; y=1300-1520 arası. Üst 190 px, alt 380 px, sağ 120 px boş.
- Ses: seslendirme.py, Supertonic 3, ses no 9: https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 . pip install sherpa-onnx. Müzik numpy ile üretilir, konuşmada kısılır, -14 LUFS. Açıklamada seslendirmenin yapay olduğu yazılır.
- Görüntü (kanal sahibinin isteği, 24 Aralık 2026): çizim/animasyon görünümü OLMASIN, fotoğraf gerçekliğinde olsun. Kaynak 1: images-api.nasa.gov / images-assets.nasa.gov (ağ izni varsa gerçek video). Kaynak 2 (her zaman açık): https://github.com/nasa/NASA-3D-Resources 'Images and Textures' klasörü, telifsiz gerçek fotoğraflar; sparse-checkout ile al.
- Çekilemeyen sahneler gerçek fotoğraf dokuları ve fizik tabanlı ışık/su/parçacık ile fotogerçekçi kurulur. Örnek kalite: videolar/001-...-v2.mp4 ve uretim/001/ (sea.c gece denizi, sp.py uzay ve parçalanma, mk.py kurgu). Videoda 'Kurgu senaryo' yazısı bulunur.
- 001 sahneleri aynen tekrar kullanılmaz; yöntemler geliştirilebilir.

## Sinematik tarz (kanal sahibinin isteği, 24 Aralık 2026; 003'ten itibaren geçerli, eski biçim kurallarının önündedir)
İstek: "sinema tarzı, Dune filmindeki gibi, farklı görüntüler, farklı anlatımlar". Örnek: uretim/003/.
- Görüntü: devasa ölçek ve minicik insan silüetleri; ağır, tek yönde süzülen kamera; alçak güneş, uzun gölge, pus ve toz katmanları; az renkli, soluk palet; hafif film greni ve parlama. Her çekim ayrı bir görüntü olsun, arka arkaya iki uzay küresi koyma.
- Konu değişince dünya da değişsin: çöl 003'te kullanıldı. Sıradakiler buz, okyanus, fırtına, orman, volkan, şehir gibi başka ortamlar ve başka paletler olsun.
- Anlatım: kısa, şiirsel, ağır cümleler; aralarda sessizlik. Ses: uretim/003/ses.py (ses 9, hız 0.80, hafif kalınlaştırılmış, derin yankı).
- Müzik: her bölüme özgün; kalın dronlar, büyük davullar, sözsüz ses (uretim/003/muzik.py yöntemi). Var olan bir film müziğinin ezgisi taklit edilmez.
- Yazı: Montserrat, geniş aralıklı ince üst satır + kalın alt satır, yumuşak belirme (uretim/003/kurgu.py text).
- Yalnızca genel hava örnek alınır. Hiçbir filmin karakteri, yaratığı, aracı, kostümü, logosu, adı, repliği ya da sahnesi kullanılmaz; başlık, açıklama ve etiketlere film adı yazılmaz.
- Süre: önceki bölümlerden biraz daha uzun, 50-59 sn (kanal sahibi "bir tık daha uzun" istedi).
- İlginçlik: her bölümde şaşırtan bir unsur olsun; kanal sahibi Anunnaki ve benzeri kadim, mitolojik dev figürleri örnek verdi (003'te heykel olarak kullanıldı). Mitoloji "anlatılır, inanılır" diye verilir, gerçek ya da bilim gibi sunulmaz. Aynı heykeller her bölümde tekrarlanmaz.
- Onayladığı öğeler: turuncu kum tonu, yavaş kamera, kum fırtınası, derin uğultulu bas.
- Araçlar: uretim/003/heykel.c (col.c'yi içerir; kum, arazi, toz fırtınası, taş heykel) gcc -O3 -march=native -ffast-math -shared -fPIC -o heykel.so heykel.c -lm ile derlenir, COL=heykel.so; cl.py sarmalar, kurgu.py insan silüeti ve renk işlemini içerir.

## GERÇEK GÖRÜNTÜ KURALI (kanal sahibinin geri bildirimi, 31 Aralık 2026; 007'den itibaren geçerli, yukarıdaki bütün görüntü ve süre kurallarının önündedir)
006 için söyledikleri: görüntü animasyon gibi, ilgi çekici değil; insan figürleri çizgi film karakteri gibi; lavlar daha ayrıntılı olmalıydı; videolar biraz daha uzun olsun; özellikle HD ve gerçeğinden farksız olsun.
- Çekimlerin temeli GERÇEK video ve fotoğraftır. Kaynaklar (ağ izni varsa): images-api.nasa.gov / images-assets.nasa.gov, www.usgs.gov, commons.wikimedia.org / upload.wikimedia.org. Yalnızca kamu malı, CC0 ya da CC BY (ticari kullanıma ve değişikliğe açık); her klibin lisansı ve yapımcısı KAYNAK.md'ye ve açıklamaya yazılır. En az 1080 piksel genişliğe yetecek kaynak seç; küçük kaynağı büyütme.
- Kodla yapılan iş yalnızca gerçek görüntünün üstüne eklenen etkilerdir (renk, pus, kül, birleştirme). uretim/001-006'daki gibi baştan sona hesaplanmış sahne kullanılmaz.
- Elle çizilen insan silüeti (sahne.py `kisi`) KULLANILMAZ. İnsan ancak gerçek çekimde, tanınmayacak uzaklıkta ya da arkadan görünür; yoksa insansız anlat.
- Yakın ayrıntı çekimi şart: her bölümde konunun dokusunu gösteren en az 3 yakın plan (ör. akan lav, çatlayan kabuk, buhar).
- Süre 50-59 sn; 10-14 kısa ve hareketli çekim. 1080x1920, 12 Mbps civarı, 90 MB altı.
- Gerçek görüntüye ulaşılamıyorsa bölüm yayınlanmaz; kanal sahibine eksik olan izin bildirilir.
- Erişim denemesi (31 Aralık 2026): images-api/images-assets.nasa.gov AÇIK (4K-8K fotoğraf, 4K ISS videosu: jsc2022m000172_Earth_in_4K_Expedition_65_Edition; ffmpeg -ss ile yalnızca gereken bölümü çek). commons.wikimedia.org arama AÇIK, ama upload.wikimedia.org büyük dosyada 429 veriyor ("less disruptive approach"): zorlama, tekrar tekrar deneme. www.usgs.gov 403. Bu yüzden Wikimedia/USGS dosyası gerekiyorsa kanal sahibinden iste; kendi kendine çalışan bölümlerde NASA görüntüsüyle anlatılabilen konu seç.
- Doğrulanmış gerçek patlama fotoğrafları (NASA, kamu malı): iss005e19024 (Etna 2002), iss013e24184 (Cleveland 2006), iss020e009048 (Sarıçev 2009), iss036e002105 (Pavlof 2013).
