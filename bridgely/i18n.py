"""Turkish / English. English text is the key; `_()` returns the Turkish version when Turkish is on."""

from __future__ import annotations

LANG = "tr"

TR = {
    # navigation
    "Home": "Ana sayfa", "Transfers": "Aktarımlar", "Send to phone": "Telefona gönder", "Devices": "Cihazlar",
    "Settings": "Ayarlar",
    # home
    "Connect your phone": "Telefonunu bağla",
    "Files, clipboard, mouse, media and power. Over your own Wi-Fi, nothing goes through the internet.":
        "Dosya, pano, fare, medya ve güç. Kendi Wi-Fi ağın üzerinden; hiçbir şey internete çıkmaz.",
    "Open the camera on your phone": "Telefonunda kamerayı aç",
    "Point it at this code": "Bu koda tut",
    "Tap Connect on the page that opens": "Açılan sayfada Bağlan'a dokun",
    "Phone and PC must be on the same Wi-Fi.": "Telefon ve bilgisayar aynı Wi-Fi ağında olmalı.",
    "New QR code": "Yeni QR kodu", "Can't connect?": "Bağlanamıyor musun?", "Copy link": "Linki kopyala",
    "Link copied": "Link kopyalandı", "Network": "Ağ",
    "No phone connected yet": "Henüz bağlı telefon yok", "{name} is connected": "{name} bağlı",
    "{n} phones connected": "{n} telefon bağlı",
    "Send a file": "Dosya gönder", "Pick files for your phone": "Telefona dosya seç",
    "Send text": "Yazı gönder", "A note, link or code": "Not, link ya da kod",
    "Find my phone": "Telefonumu bul", "Make it ring": "Telefonu çaldır",
    "Recent activity": "Son hareketler", "Nothing has moved yet.": "Henüz bir şey gönderilmedi.",
    "Waiting for a phone": "Telefon bekleniyor", "Connected": "Bağlandı",
    "The old code no longer works. Phones that are already connected stay connected.":
        "Eski kod artık çalışmaz. Önceden bağlanmış telefonlar bağlı kalır.",
    # transfers
    "Open folder": "Klasörü aç", "Clear finished": "Bitenleri temizle",
    "Files from your phone and files your phone downloaded appear here.":
        "Telefondan gelen ve telefonun indirdiği dosyalar burada görünür.",
    "Received": "Alındı", "Sent": "Gönderildi", "Failed": "Başarısız", "Receiving": "Alınıyor",
    "Sending": "Gönderiliyor", "from {device}": "{device} cihazından", "to {device}": "{device} cihazına",
    "Open": "Aç", "Show in folder": "Klasörde göster", "{name} received": "{name} alındı",
    # send
    "Drop files here": "Dosyaları buraya bırak", "or": "ya da", "Choose files": "Dosya seç",
    "They appear on your phone under Files. Tap to download.":
        "Telefonda Dosyalar sekmesinde görünür. Dokununca iner.",
    "Waiting on your phone": "Telefonda bekleyenler", "Remove": "Kaldır",
    "Text for your phone": "Telefona yazı", "Type or paste…": "Yaz ya da yapıştır…", "Send": "Gönder",
    "Sent to your phone": "Telefona gönderildi", "No phone is connected": "Bağlı telefon yok",
    "Added for your phone": "Telefon için eklendi",
    # devices
    "Paired phones": "Eşleşmiş telefonlar", "Online": "Çevrimiçi", "Last seen {ago}": "Son görülme: {ago}",
    "Ring": "Çaldır", "Forget": "Unut",
    "No phones yet. Scan the QR code on the home page to add one.":
        "Henüz telefon yok. Eklemek için ana sayfadaki QR kodunu okut.",
    "Forget {name}?": "{name} unutulsun mu?",
    "It will need to scan the QR code again to connect.": "Tekrar bağlanmak için QR kodunu okutması gerekecek.",
    "Ringing {name}…": "{name} çalıyor…", "Stop": "Durdur", "{name} was found": "{name} bulundu",
    "paired {date}": "eşleşme {date}",
    # settings
    "General": "Genel", "Language": "Dil", "Theme": "Tema", "System": "Sistem", "Dark": "Koyu", "Light": "Açık",
    "Start with Windows": "Windows ile başlat", "Runs quietly in the tray": "Tepside sessizce çalışır",
    "\"Send to\" menu": "\"Gönder\" menüsü",
    "Right-click any file › Send to › Bridgely": "Bir dosyaya sağ tıkla › Gönder › Bridgely",
    "Keep running when closed": "Kapatınca arka planda çalışsın",
    "The window hides to the tray": "Pencere tepsiye küçülür",
    "What your phone may do": "Telefon neleri yapabilir",
    "Send and receive files": "Dosya gönderme ve alma", "Clipboard and links": "Pano ve linkler",
    "Share what you copy, open links": "Kopyaladıklarını paylaş, link aç",
    "Mouse and keyboard": "Fare ve klavye", "Touchpad, typing, shortcuts": "Touchpad, yazma, kısayollar",
    "Media keys": "Medya tuşları", "Play, pause, volume, slides": "Oynat, duraklat, ses, sunum",
    "Power": "Güç", "Lock, sleep, restart, shut down": "Kilitle, uyut, yeniden başlat, kapat",
    "See the screen": "Ekranı görme", "Live view and screenshots": "Canlı izleme ve ekran görüntüsü",
    "PC status": "Bilgisayar durumu", "CPU, memory, disk, battery, network": "İşlemci, bellek, disk, pil, ağ",
    "Files": "Dosyalar", "Save incoming files to": "Gelen dosyaların kaydedileceği yer", "Change": "Değiştir",
    "Connection": "Bağlantı", "Port": "Port", "Apply": "Uygula",
    "About": "Hakkında", "Data folder": "Veri klasörü", "Version {v}": "Sürüm {v}",
    "Open source on GitHub": "GitHub'da açık kaynak",
    "Restart Bridgely to apply.": "Uygulamak için Bridgely'yi yeniden başlat.",
    # power countdown
    "Shutting down": "Bilgisayar kapanıyor", "Restarting": "Yeniden başlatılıyor", "Going to sleep": "Uyku moduna geçiliyor",
    "Requested from {device}": "{device} istedi", "Cancel": "İptal", "Do it now": "Şimdi yap",
    "Shutdown scheduled for {time}": "Kapatma {time} için zamanlandı", "Scheduled shutdown cancelled":
        "Zamanlanmış kapatma iptal edildi",
    # network help
    "Phone can't connect": "Telefon bağlanamıyor",
    "Windows may be blocking the connection. Bridgely can fix the two usual causes with one admin prompt.":
        "Windows bağlantıyı engelliyor olabilir. Bridgely en sık iki nedeni tek bir yönetici onayıyla düzeltebilir.",
    "Network set to Public: {names}": "Ağ Ortak olarak ayarlı: {names}",
    "Firewall rules block Bridgely: {n}": "Bridgely'yi engelleyen güvenlik duvarı kuralı: {n}",
    "Nothing obvious found on this PC.": "Bu bilgisayarda belirgin bir sorun bulunmadı.",
    "Some networks (school, office, cafés) don't let devices see each other. Try your phone's hotspot.":
        "Bazı ağlar (okul, iş yeri, kafe) cihazların birbirini görmesine izin vermez. Telefonunun hotspot'unu dene.",
    "Fix it": "Düzelt", "Close": "Kapat", "Checking…": "Kontrol ediliyor…",
    "Approve the Windows prompt, then try the QR code again.":
        "Windows onay penceresini onayla, sonra QR kodunu tekrar dene.",
    # tray & misc
    "Show Bridgely": "Bridgely'yi göster", "Quit": "Çık",
    "Bridgely keeps running here. Right-click for options.": "Bridgely burada çalışmaya devam ediyor. Seçenekler için sağ tıkla.",
    "Port {port} is busy. Bridgely is using {used}.": "{port} portu dolu. Bridgely {used} portunu kullanıyor.",
    "Couldn't start the connection server": "Bağlantı sunucusu başlatılamadı",
    "Phone typed on your PC": "Telefondan yazıldı", "From {device}": "{device} cihazından",
    "just now": "şimdi", "{n} min ago": "{n} dk önce", "{n} h ago": "{n} sa önce", "{n} days ago": "{n} gün önce",
    "{device} copied to your clipboard": "{device} panoya kopyaladı",
    "{device} connected": "{device} bağlandı", "New phone paired: {device}": "Yeni telefon eşleşti: {device}",
    "Send files to your phone": "Telefona dosya gönder",
}

TR.update({
    "Phone backup": "Telefon yedeği", "Shortcut keys": "Kısayol tuşları",
    "Your own buttons on the phone, like a Stream Deck. Each one can press keys, type text, open apps and links, control media, or do several of these in a row.":
        "Telefonda kendi tuşların, Stream Deck gibi. Her biri tuşlara basabilir, yazı yazabilir, uygulama ve link açabilir, medyayı yönetebilir ya da bunları art arda yapabilir.",
    "Activity": "Geçmiş", "Everything your phones did on this PC, newest first.":
        "Telefonlarının bu bilgisayarda yaptığı her şey, en yenisi üstte.",
    "Clear": "Temizle", "Nothing yet.": "Henüz bir şey yok.", "Automations": "Otomasyonlar",
    "Add folder": "Klasör ekle", "None": "Yok", "More folders the phone may browse": "Telefonun gezebileceği diğer klasörler",
    "Open the copied link on the phone": "Kopyalanan linki telefonda aç", "Packing {name}…": "{name} paketleniyor…",
    "Desktop": "Masaüstü", "Documents": "Belgeler", "Downloads": "İndirilenler", "Pictures": "Resimler",
    "Videos": "Videolar", "Music": "Müzik", "{device}: {what}": "{device}: {what}",
    "{device} pressed “{label}”": "{device} “{label}” tuşuna bastı",
    "Browse PC folders": "Bilgisayarda klasör gezme",
    "Desktop, Documents, Downloads, Pictures, Videos, Music": "Masaüstü, Belgeler, İndirilenler, Resimler, Videolar, Müzik",
    "Run the buttons on the Shortcut keys page": "Kısayol tuşları sayfasındaki butonları çalıştırma",
    "Open apps and links": "Uygulama ve link açma", "Start programs from the phone": "Telefondan program başlatma",
    "Lock the PC when my phone leaves": "Telefonum ayrılınca bilgisayarı kilitle",
    "After {n} seconds without a connected phone": "Bağlı telefon kalmadıktan {n} saniye sonra",
    "Tell my phone about the PC battery": "Bilgisayarın pil durumunu telefona bildir",
    "Low (20%) and fully charged": "Azaldığında (%20) ve dolduğunda",
    "Tell my phone when a download finishes": "İndirme bitince telefona bildir",
    "Watches the Downloads folder": "İndirilenler klasörünü izler",
    "Tell my phone when a watched program closes": "İzlenen bir program kapanınca telefona bildir",
    "Pick programs on the phone under PC › Programs": "Programları telefonda PC › Programlar bölümünden seç",
    "Turned off in Settings: {perm}": "Ayarlar'da kapalı: {perm}",
    "{device} left a note on the desktop": "{device} masaüstüne not bıraktı",
    "PC locked because your phone left": "Telefonun ayrıldığı için bilgisayar kilitlendi",
    "There is no link on the clipboard": "Panoda link yok", "{device} opened {url}": "{device} {url} adresini açtı",
    "{device} opened {app}": "{device} {app} uygulamasını açtı", "{device} closed a program": "{device} bir programı kapattı",
    "{device} typed on your PC": "{device} bilgisayarda yazı yazdı", "{device} downloaded {name}": "{device} {name} dosyasını indirdi",
    "{device} disconnected": "{device} bağlantısı kesildi",
    "Key combination": "Tuş kombinasyonu", "Type text": "Yazı yaz", "Open link, program or file": "Link, program ya da dosya aç",
    "Open an app": "Uygulama aç", "Media key": "Medya tuşu", "Lock / display off": "Kilitle / ekranı kapat",
    "Put on clipboard": "Panoya koy", "Wait": "Bekle", "Run command": "Komut çalıştır",
    "Play / pause": "Oynat / duraklat", "Next": "İleri", "Previous": "Önceki", "Volume up": "Sesi aç",
    "Volume down": "Sesi kıs", "Mute": "Sessiz", "Lock": "Kilitle", "Display off": "Ekranı kapat",
    "Click and press keys": "Tıkla ve tuşlara bas", "Icon": "Simge", "Page": "Sayfa", "Button name": "Tuş adı",
    "Add step": "Adım ekle", "Try it": "Dene", "Move left": "Sola taşı", "Move right": "Sağa taşı",
    "Delete button": "Tuşu sil", "Rename": "Yeniden adlandır", "Page name": "Sayfa adı", "New page": "Yeni sayfa",
    "Steps": "Adımlar", "Delete page": "Sayfayı sil", "New button": "Yeni tuş",
    "These buttons appear on your phone under Keys. Pick one to edit it, or add a new one with +. Right-click a page to rename or delete it.":
        "Bu tuşlar telefonda Tuşlar sekmesinde görünür. Düzenlemek için birini seç ya da + ile yenisini ekle. Bir sayfayı yeniden adlandırmak veya silmek için sağ tıkla.",
    "No steps yet. Add what this button should do.": "Henüz adım yok. Bu tuşun ne yapacağını ekle.",
    "Skip": "Geç", "Welcome to Bridgely": "Bridgely'ye hoş geldin",
    "Your phone becomes a remote, a touchpad, a file bridge and a shortcut panel for this PC. Everything stays on your own Wi-Fi.":
        "Telefonun bu bilgisayar için kumanda, touchpad, dosya köprüsü ve kısayol paneli olur. Her şey kendi Wi-Fi ağında kalır.",
    "Connect in one scan": "Tek okutmayla bağlan",
    "Scan the QR code on the home page with your phone's camera. Nothing to install on the phone; add it to the home screen to use it like an app.":
        "Ana sayfadaki QR kodunu telefon kamerasıyla okut. Telefona bir şey kurman gerekmez; ana ekrana eklersen uygulama gibi açılır.",
    "Make your own shortcut keys": "Kendi kısayol tuşlarını yap",
    "On the Shortcut keys page, build buttons that press keys, type text or open apps. They show up on your phone like a Stream Deck.":
        "Kısayol tuşları sayfasında tuşlara basan, yazı yazan ya da uygulama açan butonlar yap. Telefonunda Stream Deck gibi görünür.",
    "Always within reach": "Hep elinin altında",
    "Closing the window keeps Bridgely in the tray. Right-click any file › Send to › Bridgely to put it on your phone.":
        "Pencereyi kapatınca Bridgely tepside kalır. Bir dosyayı telefona atmak için sağ tıkla › Gönder › Bridgely.",
    "Get started": "Başla",
    "power_lock": "kilitledi", "power_monitor": "ekranı kapattı", "power_sleep": "uyku istedi",
    "power_restart": "yeniden başlatma istedi", "power_shutdown": "kapatma istedi", "power_cancel": "kapatmayı iptal etti",
    "battery_low": "Pil azaldı", "battery_full": "Pil doldu", "process_ended": "Program kapandı",
    "download_done": "İndirme bitti",
})

EN = {
    "power_lock": "locked the PC", "power_monitor": "turned off the display", "power_sleep": "asked to sleep",
    "power_restart": "asked to restart", "power_shutdown": "asked to shut down", "power_cancel": "cancelled the shutdown",
    "battery_low": "Battery low", "battery_full": "Battery full", "process_ended": "Program closed",
    "download_done": "Download finished",
}


def set_lang(lang: str) -> None:
    global LANG
    LANG = lang if lang in ("tr", "en") else "tr"


def _(text: str, **kw) -> str:
    s = TR.get(text, text) if LANG == "tr" else EN.get(text, text)
    return s.format(**kw) if kw else s
