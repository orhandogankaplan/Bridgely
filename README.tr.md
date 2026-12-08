# Bridgely

**Telefonunla Windows bilgisayarın arasında bir köprü.** Tek bir QR kodu okut; telefonundan dosya gönder, panoyu paylaş, telefonu touchpad ve klavye olarak kullan, müziği ve sunumu yönet, ekranı izle, bilgisayarı kilitle, uyut ya da kapat. Her şey kendi Wi-Fi ağında kalır; internete hiçbir şey çıkmaz, hesap gerekmez.

[English](README.md)

## Neler yapıyor

| Telefonda | |
|---|---|
| **Dosyalar** | Fotoğraf, video ve her türlü dosyayı gönder; bağlantı koparsa kaldığı yerden devam eder. Çek ve gönder, belge tara (sayfaları netleştirip tek PDF yapar), fotoğrafları yedekle (daha önce gönderilenleri atlar), bilgisayardaki klasörleri gez ve indir. |
| **Pano** | Ortak pano, linki PC'de aç, imlece yaz, masaüstüne yapışkan not bırak. PC'den gelen linki tek dokunuşla aç. |
| **Kumanda** | Touchpad, Ctrl/Alt/Shift/Win'li canlı klavye, ekranın birebir küçüğü olan tablet modu (çizim için). |
| **Tuşlar** | Stream Deck gibi kendi kısayol tuşların: sayfalar, renk, simge; tuş kombinasyonu, yazı, link/program/uygulama açma, medya, bekleme adımlarını art arda çalıştırır. Telefonda ve PC'de düzenlenir. Bilgisayardaki tüm uygulamalar ikonlarıyla listelenir. |
| **Medya** | Şu an çalan şarkı (kapak, sanatçı, ilerleme, ileri sarma), ses seviyesi, uygulama bazında ses mikseri, sunum modu. |
| **PC** | Canlı işlemci, bellek, disk, pil, ağ grafiği, parlaklık. Ekranı canlı izle ve dokunarak yönet (tıkla, sağ tık, sürükle, klavye), çoklu monitör. Programlar listesi: kapanınca haber ver ya da kapat. Kilitle, ekranı kapat, uyut, yeniden başlat, kapat (zamanlayıcıyla). |
| **Diğer** | Bildirimler (indirme bitti, pil azaldı/doldu, izlenen program kapandı), sesli/yazılı komutlar ("sesi %30 yap", "Spotify aç"), tema ve vurgu rengi, ana ekran ikonundan hızlı kısayollar. |

Bilgisayarda:

- Windows 11 tarzı pencere, Türkçe ve İngilizce, ilk açılışta tanıtım turu.
- **Kısayol tuşları** düzenleyicisi: tuşu basarak kaydet, adım ekle, dene. Yalnızca PC'de tanımlanabilen "komut çalıştır" adımı.
- **Geçmiş**: telefonların bilgisayarda yaptığı her şey.
- **Otomasyonlar**: telefonun ayrılınca bilgisayarı kilitle, pil ve indirme bildirimleri.
- Dosyaları pencereye sürükle ya da sağ tıkla › **Gönder › Bridgely**; klasörler zip olarak gider.
- Masaüstünde yapışkan notlar, telefonu çaldırma, her özellik için ayrı izin anahtarı.

Telefon tarafı, bilgisayarın sunduğu bir web uygulamasıdır. Telefona bir şey kurmak gerekmez.

## Kurulum

1. [Python 3.10+](https://www.python.org/downloads/) kur (*Add python.exe to PATH* kutusunu işaretle).
2. Bu depoyu indir ve **install.bat** dosyasına çift tıkla.
3. Ekrandaki QR kodunu telefonunun kamerasıyla okut ve **Bağlan**'a dokun. Windows Güvenlik Duvarı sorarsa özel ağlarda izin ver.

Ya da [Releases](../../releases) sayfasından `Bridgely-…-windows.zip` dosyasını indir, klasöre çıkar ve `Bridgely.exe`'yi çalıştır.

## Güvenlik

- Bir telefon ancak bilgisayardaki QR kodunu okutarak eşleşebilir. Her kod bir kez çalışır; bir telefon eşleşince yeni kod üretilir.
- Her telefona kendine ait rastgele bir anahtar verilir. Bilgisayar bu anahtarın yalnızca özetini (hash) saklar. **Cihazlar** bölümünden bir telefonu unutursan bağlantısı anında kesilir.
- Gelen dosyaların adları temizlenir; telefon yalnızca indirme klasörüne yazabilir. Telefon sadece senin onun için eklediğin dosyaları indirebilir.
- Trafik yerel ağında kalır, ama şifrelenmez (yerel ağda düz HTTP). Bu yüzden ev Wi-Fi'ı ya da telefonunun hotspot'u gibi güvendiğin ağlarda kullan.
- Ayarlar ve eşleşmiş telefon listesi bu klasörde değil, `%APPDATA%\Bridgely` içinde durur.

## .exe oluşturma

`build.bat` dosyasını çalıştır. `dist\Bridgely\Bridgely.exe` oluşur. Inno Setup 6 kuruluysa `dist\Bridgely-Setup.exe` de oluşur.

## Lisans

MIT
