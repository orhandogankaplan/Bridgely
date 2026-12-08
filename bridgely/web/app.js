/* Bridgely phone app. No framework, no build step: the PC serves this file as is. */
(() => {
'use strict';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const store = {
  get(k, d) { try { const v = localStorage.getItem('bridgely.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('bridgely.' + k, JSON.stringify(v)); } catch {} },
  del(k) { try { localStorage.removeItem('bridgely.' + k); } catch {} },
};

/* ---------------------------------------------------------------- strings */
const STR = {
  tr: {
    pair_title: 'Bu telefonu bağla', pair_sub: 'Bilgisayarındaki Bridgely bu telefonu tanıyacak. Bir sonraki sefer QR okutman gerekmez.',
    device_name: 'Telefonun adı', connect: 'Bağlan', scan_title: 'QR kodunu okut',
    scan_sub: "Bilgisayarında Bridgely'yi aç ve ekrandaki QR kodunu telefonunun kamerasıyla okut.",
    scan_1: "Bilgisayarda Bridgely'yi aç", scan_2: 'Kamerayı QR koduna tut', scan_3: "Açılan sayfada Bağlan'a dokun",
    tab_files: 'Dosyalar', tab_clip: 'Pano', tab_remote: 'Kumanda', tab_media: 'Medya',
    send_media: 'Fotoğraf ve video', to_pc: 'Bilgisayara gönder', send_file: 'Dosya', any_type: 'Her türlü dosya',
    from_pc: 'Bilgisayardan gelenler',
    outbox_empty: 'Bilgisayarda bir dosyayı Bridgely penceresine sürükle ya da sağ tıklayıp Gönder menüsünden telefona yolla. Burada görünecek.',
    pc_clipboard: 'Bilgisayarın panosu', copy: 'Kopyala', open: 'Aç', send_to_pc: 'Bilgisayara gönder', paste: 'Yapıştır',
    compose_ph: 'Yazı, link, kod…', to_clipboard: 'Panoya koy', type_it: 'İmlece yaz', open_on_pc: "PC'de aç",
    history: 'Geçmiş', clip_empty: 'Bilgisayarda bir şey kopyaladığında burada belirir. Dokununca telefonuna kopyalanır.',
    nothing_copied: 'Henüz bir şey kopyalanmadı',
    touchpad: 'Touchpad', keyboard: 'Klavye', shortcuts: 'Kısayollar',
    hint_move: 'Parmağını kaydır: imleç oynar', hint_tap: 'Dokun: tıkla · İki parmak: kaydır', hint_drag: 'İki kez dokunup tut: sürükle',
    left: 'Sol', right: 'Sağ', live_typing: 'Yazdığın anında bilgisayara gider', live_ph: 'Yazmaya başla…',
    player: 'Oynatıcı', presentation: 'Sunum', player_sub: 'Spotify, YouTube, VLC… bilgisayarda çalan her şey',
    reset: 'Sıfırla', back: 'Geri', forward: 'İleri', start: 'Başlat', black: 'Siyah ekran', end: 'Bitir',
    memory: 'Bellek', battery: 'Pil', download: 'İndirme', upload: 'Yükleme', screen: 'Ekran',
    screenshot: 'Ekran görüntüsü al', power: 'Güç',
    p_lock: 'Kilitle', p_monitor: 'Ekranı kapat', p_sleep: 'Uyku', p_restart: 'Yeniden başlat', p_shutdown: 'Kapat',
    cancel: 'İptal', now: 'Şimdi', hold: 'Basılı tut',
    settings: 'Ayarlar', connected_to: 'Bağlı bilgisayar', this_device: 'Bu telefon', language: 'Dil',
    pad_speed: 'Touchpad hızı', natural_scroll: 'Doğal kaydırma', haptics: 'Titreşim',
    unpair: 'Bu telefonun bağlantısını kaldır',
    screen_hint: 'Burası sadece izleme ekranı. İki parmakla yakınlaştırabilirsin.',
    ring_title: 'Buradayım!', ring_sub: 'Bilgisayarından telefonunu arıyorlar.', found_it: 'Buldum',
    connecting: 'Bağlanıyor', offline: 'Bağlantı yok', retrying: 'Yeniden deneniyor',
    sending: 'Gönderiliyor', sent: 'Gönderildi', failed: 'Gönderilemedi', waiting: 'Sırada',
    received_file: 'Bilgisayardan dosya geldi', copied: 'Kopyalandı', copied_to_phone: 'Telefona kopyalandı',
    on_pc_clipboard: 'Bilgisayarın panosuna kondu', typed: 'Bilgisayarda yazıldı', opened: 'Bilgisayarda açıldı',
    pc_copied: 'Bilgisayarda kopyalandı', msg_from_pc: 'Bilgisayardan mesaj',
    denied: 'Bu özellik bilgisayarda kapalı', bad_code: 'Bu QR kodu eskimiş. Bilgisayardaki yeni QR kodunu okut.',
    busy: 'Çok fazla deneme. Bir dakika sonra tekrar dene.', no_pc: 'Bilgisayara ulaşılamadı. Aynı Wi-Fi ağında mısınız?',
    lock_sub: 'Bilgisayar kilit ekranına geçecek.', monitor_sub: 'Ekran kararır, fareyi oynatınca açılır.',
    sleep_t: 'Uyku moduna alınsın mı?', sleep_sub: 'Bilgisayar uyur. Uyandırmak için bilgisayarın başına geçmen gerekir.',
    restart_t: 'Yeniden başlatılsın mı?', restart_sub: 'Kaydedilmemiş işler kaybolabilir. Bilgisayarda 10 saniyelik iptal süresi olur.',
    shutdown_t: 'Bilgisayar kapatılsın mı?', shutdown_sub: 'Kaydedilmemiş işler kaybolabilir. Bilgisayarda 10 saniyelik iptal süresi olur.',
    scheduled: 'Kapanacak:', schedule_cancelled: 'Zamanlanmış kapatma iptal edildi', power_sent: 'Komut gönderildi',
    locked: 'Bilgisayar kilitlendi', monitor_off: 'Ekran kapatıldı',
    unpair_confirm: 'Bu telefonun bağlantısı kaldırılsın mı? Tekrar bağlanmak için QR okutman gerekir.',
    shot_saved: 'Ekran görüntüsü indiriliyor', just_now: 'şimdi', min_ago: 'dk önce', hour_ago: 'sa önce',
    uptime: 'Açık kalma', items: 'öğe', link: 'Link', text: 'Yazı', code: 'Kod',
    sc_copy: 'Kopyala', sc_paste: 'Yapıştır', sc_cut: 'Kes', sc_undo: 'Geri al', sc_redo: 'Yinele', sc_all: 'Tümünü seç',
    sc_save: 'Kaydet', sc_find: 'Bul', sc_desktop: 'Masaüstünü göster', sc_switch: 'Pencere değiştir',
    sc_snip: 'Ekran alıntısı', sc_taskmgr: 'Görev Yöneticisi', sc_close: 'Pencereyi kapat', sc_newtab: 'Yeni sekme',
    sc_closetab: 'Sekmeyi kapat', sc_reopen: 'Kapanan sekmeyi aç', sc_full: 'Tam ekran', sc_refresh: 'Yenile',
    sc_explorer: 'Dosya Gezgini', sc_emoji: 'Emoji paneli', sc_vd: 'Masaüstleri arası', sc_zoomin: 'Yakınlaştır',
    sc_zoomout: 'Uzaklaştır', sc_lock: 'Kilitle',
    alt_f4_confirm: 'Bilgisayarda öndeki pencere kapatılacak.',
    tab_deck: 'Tuşlar', snap: 'Çek ve gönder', scan_doc: 'Belge tara', backup: 'Yedekle', browse_pc: 'Bilgisayarda gez',
    link_from_pc: 'Bilgisayardan link', as_note: 'Masaüstüne not', tablet: 'Tablet',
    tablet_hint: 'Bu alan bilgisayar ekranının küçük bir kopyası. Parmağın neredeyse imleç oraya gider; dokunup sürükleyince çizer.',
    clear_ink: 'Mürekkebi sil', hover_mode: 'Sadece imleç', edit: 'Düzenle', done: 'Bitti', keys_tab: 'Tuşlarım',
    apps_tab: 'Uygulamalar', search_apps: 'Uygulama ara', programs: 'Programlar', watch_screen: 'Ekranı izle ve yönet',
    appearance: 'Görünüm', th_system: 'Sistem', th_dark: 'Koyu', th_light: 'Açık', accent: 'Vurgu rengi', pc_color: 'PC',
    edit_key: 'Tuşu düzenle', name: 'Ad', color: 'Renk', icon: 'Simge', steps: 'Adımlar', move_left: 'Sola taşı',
    move_right: 'Sağa taşı', delete_key: 'Tuşu sil', send: 'Gönder',
    scan_sub2: 'Her sayfanın fotoğrafını çek. Bridgely sayfaları netleştirir ve tek bir PDF olarak bilgisayara yollar.',
    add_page: 'Sayfa ekle', doc_mode: 'Belge modu (siyah-beyaz, keskin)',
    procs_sub: 'Zile dokun: program kapanınca haber vereyim. Kapatmak için çarpıyı basılı tut.',
    notifications: 'Bildirimler', clear: 'Temizle',
    no_notifications: 'Bilgisayardan gelen bildirimler burada görünür: indirme bitti, pil azaldı, izlediğin program kapandı.',
    command: 'Komut', cmd_sub: 'Yaz ya da klavyedeki mikrofonla söyle.', cmd_ph: 'Örn. sesi %30 yap', note_sub: 'Yazdığın, bilgisayarın masaüstünde yapışkan not olarak belirir.',
    note_ph: 'Not…', put_on_desktop: 'Masaüstüne koy', watch: 'İzle', control: 'Yönet', right_click: 'Sağ tık',
    new_key: 'Yeni tuş', page_name: 'Sayfa adı', new_page: 'Yeni sayfa', delete_page_q: 'Bu sayfa silinsin mi?',
    rename_or_delete: 'Sayfayı yeniden adlandırmak için yeni ad yaz. Silmek için boş bırak.',
    st_keys: 'Tuş kombinasyonu', st_text: 'Yazı yaz', st_open: 'Link ya da program aç', st_app: 'Uygulama aç',
    st_media: 'Medya tuşu', st_power: 'Kilitle / ekranı kapat', st_clip: 'Panoya koy', st_wait: 'Bekle', st_command: 'PC komutu',
    cmd_locked: 'Bu komut PC\'de tanımlandı, telefondan değiştirilemez.', key_ph: 'C, F5, Enter, ←',
    m_play: 'Oynat / duraklat', m_next: 'Sonraki', m_prev: 'Önceki', m_stop: 'Durdur', m_volup: 'Sesi aç', m_voldown: 'Sesi kıs', m_mute: 'Sessiz',
    no_steps: 'Bu tuş henüz bir şey yapmıyor. Aşağıdan adım ekle.', saved: 'Kaydedildi', pressed: 'Basıldı',
    backup_check: 'Yedek kontrol ediliyor…', backup_none: 'Hepsi zaten yedekli', backup_n: '{n} yeni, {m} zaten yedekli',
    resuming: 'Kaldığı yerden devam ediyor', scan_making: 'PDF hazırlanıyor…', scan_sent: 'PDF bilgisayara gönderildi',
    no_pages: 'Önce bir sayfa çek', sent_note: 'Not masaüstüne kondu', fs_empty: 'Bu klasör boş', fs_denied: 'Bu klasöre erişilemiyor',
    launched: 'Açıldı', not_understood: 'Anlayamadım. Örneklere bak.', watching: 'Kapanınca haber vereceğim', closed: 'Kapatıldı',
    battery_low: 'Bilgisayarın pili azaldı', battery_full: 'Bilgisayarın pili doldu', process_ended: 'Program kapandı',
    download_done: 'İndirme bitti', loading: 'Yükleniyor…', nothing_playing: 'Şu an bir şey çalmıyor',
    ex_vol: 'Sesi %30 yap', ex_app: 'Spotify aç', ex_lock: 'Kilitle', ex_next: 'Sonraki şarkı', ex_site: 'youtube.com aç', ex_type: 'Yaz merhaba',
    brightness: 'Parlaklık', items_n: '{n} işlem',
  },
  en: {
    pair_title: 'Connect this phone', pair_sub: "Bridgely on your PC will remember this phone. Next time you won't need the QR code.",
    device_name: 'Phone name', connect: 'Connect', scan_title: 'Scan the QR code',
    scan_sub: 'Open Bridgely on your computer and scan the QR code on screen with your camera.',
    scan_1: 'Open Bridgely on your PC', scan_2: 'Point your camera at the QR code', scan_3: 'Tap Connect on the page that opens',
    tab_files: 'Files', tab_clip: 'Clipboard', tab_remote: 'Remote', tab_media: 'Media',
    send_media: 'Photos & videos', to_pc: 'Send to PC', send_file: 'File', any_type: 'Any kind of file',
    from_pc: 'From your PC',
    outbox_empty: 'Drag a file onto the Bridgely window on your PC, or right-click it and use Send to. It will show up here.',
    pc_clipboard: "PC clipboard", copy: 'Copy', open: 'Open', send_to_pc: 'Send to PC', paste: 'Paste',
    compose_ph: 'Text, a link, code…', to_clipboard: 'Put on clipboard', type_it: 'Type at cursor', open_on_pc: 'Open on PC',
    history: 'History', clip_empty: 'Copy something on your PC and it appears here. Tap to copy it to this phone.',
    nothing_copied: 'Nothing copied yet',
    touchpad: 'Touchpad', keyboard: 'Keyboard', shortcuts: 'Shortcuts',
    hint_move: 'Slide a finger to move the pointer', hint_tap: 'Tap to click · Two fingers to scroll', hint_drag: 'Double-tap and hold to drag',
    left: 'Left', right: 'Right', live_typing: 'What you type goes straight to your PC', live_ph: 'Start typing…',
    player: 'Player', presentation: 'Slides', player_sub: 'Spotify, YouTube, VLC… anything playing on your PC',
    reset: 'Reset', back: 'Back', forward: 'Next', start: 'Start', black: 'Blank', end: 'End',
    memory: 'Memory', battery: 'Battery', download: 'Download', upload: 'Upload', screen: 'Screen',
    screenshot: 'Take a screenshot', power: 'Power',
    p_lock: 'Lock', p_monitor: 'Turn off display', p_sleep: 'Sleep', p_restart: 'Restart', p_shutdown: 'Shut down',
    cancel: 'Cancel', now: 'Now', hold: 'Hold',
    settings: 'Settings', connected_to: 'Connected PC', this_device: 'This phone', language: 'Language',
    pad_speed: 'Touchpad speed', natural_scroll: 'Natural scrolling', haptics: 'Haptics',
    unpair: 'Disconnect this phone',
    screen_hint: 'View only. Pinch to zoom.',
    ring_title: "I'm here!", ring_sub: 'Someone is looking for this phone from the PC.', found_it: 'Found it',
    connecting: 'Connecting', offline: 'Offline', retrying: 'Retrying',
    sending: 'Sending', sent: 'Sent', failed: 'Failed', waiting: 'Waiting',
    received_file: 'New file from your PC', copied: 'Copied', copied_to_phone: 'Copied to this phone',
    on_pc_clipboard: "On your PC's clipboard", typed: 'Typed on your PC', opened: 'Opened on your PC',
    pc_copied: 'Copied on your PC', msg_from_pc: 'Message from your PC',
    denied: 'This feature is turned off on the PC', bad_code: 'This QR code has expired. Scan the new one on your PC.',
    busy: 'Too many tries. Wait a minute and try again.', no_pc: "Can't reach the PC. Are you on the same Wi-Fi?",
    lock_sub: 'The PC goes to the lock screen.', monitor_sub: 'The display turns off and wakes when the mouse moves.',
    sleep_t: 'Put the PC to sleep?', sleep_sub: "The PC will sleep. You'll need to wake it at the PC.",
    restart_t: 'Restart the PC?', restart_sub: 'Unsaved work may be lost. The PC shows a 10-second chance to cancel.',
    shutdown_t: 'Shut down the PC?', shutdown_sub: 'Unsaved work may be lost. The PC shows a 10-second chance to cancel.',
    scheduled: 'Shuts down at', schedule_cancelled: 'Scheduled shutdown cancelled', power_sent: 'Command sent',
    locked: 'PC locked', monitor_off: 'Display turned off',
    unpair_confirm: "Disconnect this phone? You'll need to scan the QR code to connect again.",
    shot_saved: 'Downloading screenshot', just_now: 'now', min_ago: 'min ago', hour_ago: 'h ago',
    uptime: 'Up', items: 'items', link: 'Link', text: 'Text', code: 'Code',
    sc_copy: 'Copy', sc_paste: 'Paste', sc_cut: 'Cut', sc_undo: 'Undo', sc_redo: 'Redo', sc_all: 'Select all',
    sc_save: 'Save', sc_find: 'Find', sc_desktop: 'Show desktop', sc_switch: 'Switch window',
    sc_snip: 'Snip screen', sc_taskmgr: 'Task Manager', sc_close: 'Close window', sc_newtab: 'New tab',
    sc_closetab: 'Close tab', sc_reopen: 'Reopen closed tab', sc_full: 'Full screen', sc_refresh: 'Refresh',
    sc_explorer: 'File Explorer', sc_emoji: 'Emoji panel', sc_vd: 'Next desktop', sc_zoomin: 'Zoom in',
    sc_zoomout: 'Zoom out', sc_lock: 'Lock',
    alt_f4_confirm: 'The window in front on your PC will close.',
    tab_deck: 'Keys', snap: 'Snap & send', scan_doc: 'Scan document', backup: 'Back up', browse_pc: 'Browse PC',
    link_from_pc: 'Link from your PC', as_note: 'Desktop note', tablet: 'Tablet',
    tablet_hint: 'This area is a small copy of the PC screen. Where your finger is, the pointer goes; touch and drag to draw.',
    clear_ink: 'Clear ink', hover_mode: 'Pointer only', edit: 'Edit', done: 'Done', keys_tab: 'My keys',
    apps_tab: 'Apps', search_apps: 'Search apps', programs: 'Programs', watch_screen: 'Watch and control screen',
    appearance: 'Appearance', th_system: 'System', th_dark: 'Dark', th_light: 'Light', accent: 'Accent colour', pc_color: 'PC',
    edit_key: 'Edit key', name: 'Name', color: 'Colour', icon: 'Icon', steps: 'Steps', move_left: 'Move left',
    move_right: 'Move right', delete_key: 'Delete key', send: 'Send',
    scan_sub2: 'Take a photo of each page. Bridgely cleans them up and sends one PDF to your PC.',
    add_page: 'Add page', doc_mode: 'Document mode (black & white, sharp)',
    procs_sub: 'Tap the bell to hear when a program closes. Hold the cross to close it.',
    notifications: 'Notifications', clear: 'Clear',
    no_notifications: 'Notices from your PC show up here: download finished, battery low, a watched program closed.',
    command: 'Command', cmd_sub: 'Type it, or say it with the keyboard microphone.', cmd_ph: 'e.g. volume 30', note_sub: 'It appears on your PC desktop as a sticky note.',
    note_ph: 'Note…', put_on_desktop: 'Put on desktop', watch: 'Watch', control: 'Control', right_click: 'Right click',
    new_key: 'New key', page_name: 'Page name', new_page: 'New page', delete_page_q: 'Delete this page?',
    rename_or_delete: 'Type a new name to rename the page. Leave it empty to delete it.',
    st_keys: 'Key combination', st_text: 'Type text', st_open: 'Open link or program', st_app: 'Open app',
    st_media: 'Media key', st_power: 'Lock / display off', st_clip: 'Put on clipboard', st_wait: 'Wait', st_command: 'PC command',
    cmd_locked: 'This command was set on the PC and can\'t be changed from the phone.', key_ph: 'C, F5, Enter, ←',
    m_play: 'Play / pause', m_next: 'Next', m_prev: 'Previous', m_stop: 'Stop', m_volup: 'Volume up', m_voldown: 'Volume down', m_mute: 'Mute',
    no_steps: 'This key does nothing yet. Add a step below.', saved: 'Saved', pressed: 'Pressed',
    backup_check: 'Checking backup…', backup_none: 'Everything is already backed up', backup_n: '{n} new, {m} already backed up',
    resuming: 'Resuming where it stopped', scan_making: 'Making the PDF…', scan_sent: 'PDF sent to your PC',
    no_pages: 'Take a page first', sent_note: 'Note put on the desktop', fs_empty: 'This folder is empty', fs_denied: "Can't open this folder",
    launched: 'Opened', not_understood: "I didn't get that. See the examples.", watching: "I'll tell you when it closes", closed: 'Closed',
    battery_low: 'PC battery low', battery_full: 'PC battery full', process_ended: 'Program closed',
    download_done: 'Download finished', loading: 'Loading…', nothing_playing: 'Nothing is playing',
    ex_vol: 'Volume 30', ex_app: 'Open Spotify', ex_lock: 'Lock', ex_next: 'Next song', ex_site: 'Open youtube.com', ex_type: 'Type hello',
    brightness: 'Brightness', items_n: '{n} processes',
  },
};
let lang = store.get('lang', (navigator.language || 'tr').toLowerCase().startsWith('tr') ? 'tr' : 'en');
const T = (k, v) => { let s = (STR[lang] && STR[lang][k]) || STR.tr[k] || k; if (v) for (const [a, b] of Object.entries(v)) s = s.replace('{' + a + '}', b); return s; };
function applyStrings() {
  document.documentElement.lang = lang;
  $$('[data-t]').forEach(el => { el.textContent = T(el.dataset.t); });
  $$('[data-tp]').forEach(el => { el.placeholder = T(el.dataset.tp); });
  renderDeck();
  renderOutbox();
  renderClip();
  updateScheduled();
  $$('#psChips .chip[data-delay]').forEach(c => { const d = +c.dataset.delay; if (d) c.textContent = d < 3600 ? (d / 60) + (lang === 'tr' ? ' dk' : ' min') : (d / 3600) + (lang === 'tr' ? ' sa' : ' h'); });
  if (pcInfo) $('#pcMeta').textContent = pcMetaText();
}

/* ---------------------------------------------------------------- state */
let token = store.get('token', null);
let pcInfo = null, perms = {}, device = null;
let ws = null, wsTimer = null, pingTimer = null, backoff = 400, online = false;
let outbox = [], lastClip = null, clipHistory = [], seenOutbox = new Set(store.get('seen', []));
let scheduledAt = null;
let deck = { pages: [] }, ICONS = {}, deckPage = store.get('deckPage', 0), editing = false;
let apps = null, monitors = [], monIndex = store.get('mon', 0), features = {}, npState = null, npRecv = 0;
let notes = store.get('bell', []);
const settings = { speed: store.get('speed', 1.4), natural: store.get('natural', true), haptics: store.get('haptics', true) };

const haptic = (ms = 8) => { if (settings.haptics && navigator.vibrate) try { navigator.vibrate(ms); } catch {} };

/* ---------------------------------------------------------------- island */
const island = $('#island');
let islandTimer = null;
function setIslandBase() {
  if (island.classList.contains('event')) return;
  island.classList.remove('online', 'offline', 'connecting');
  if (online) { island.classList.add('online'); $('#islandText').textContent = pcInfo ? pcInfo.name : 'Bridgely'; }
  else if (ws) { island.classList.add('connecting'); $('#islandText').textContent = T('connecting') + '…'; }
  else { island.classList.add('offline'); $('#islandText').textContent = T('offline'); }
}
function flash(text, { icon = 'check', error = false, progress = null, hold = 2300 } = {}) {
  clearTimeout(islandTimer);
  island.classList.remove('online', 'offline', 'connecting');
  island.classList.add('event');
  island.classList.toggle('error', error);
  island.classList.toggle('progress', progress !== null);
  $('.island-icon use', island).setAttribute('href', '#i-' + icon);
  $('#islandText').textContent = text;
  if (progress !== null) $('#islandBar').style.width = Math.round(progress * 100) + '%';
  if (hold) islandTimer = setTimeout(() => { island.classList.remove('event', 'error', 'progress'); setIslandBase(); }, hold);
}

/* ---------------------------------------------------------------- accent */
let pcAccent = null;
function setAccent(hex) {
  if (hex) pcAccent = hex;
  const own = store.get('accent', null);
  if (own) hex = own;
  else hex = pcAccent;
  if (!/^#[0-9a-f]{6}$/i.test(hex || '')) return;
  let [r, g, b] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
  const dark = matchMedia('(prefers-color-scheme: dark)').matches;
  const lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
  if (dark && lum < 0.38) { // Windows' default blue is too dark on black: lift it
    const k = 0.38 / Math.max(lum, 0.05);
    [r, g, b] = [r, g, b].map(v => Math.min(255, Math.round(v * k + 30)));
  }
  const acc = `rgb(${r},${g},${b})`;
  const l2 = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
  document.documentElement.style.setProperty('--accent', acc);
  document.documentElement.style.setProperty('--on-accent', l2 > 0.55 ? '#06121c' : '#fff');
}

/* ---------------------------------------------------------------- pairing */
function guessName() {
  const ua = navigator.userAgent;
  if (/iPhone/.test(ua)) return 'iPhone';
  if (/iPad/.test(ua)) return 'iPad';
  const m = ua.match(/Android [\d.]+; ([^;)]+?)(?: Build|\))/);
  if (m && !/^K$/.test(m[1])) return m[1].trim().slice(0, 40);
  return /Android/.test(ua) ? (lang === 'tr' ? 'Android telefon' : 'Android phone') : (lang === 'tr' ? 'Telefon' : 'Phone');
}
function platform() {
  const ua = navigator.userAgent;
  return /iPhone|iPad/.test(ua) ? 'ios' : /Android/.test(ua) ? 'android' : 'other';
}
function showPair() {
  $('#app').hidden = true;
  $('#pair').hidden = false;
  island.style.display = 'none';
  const code = new URLSearchParams(location.hash.slice(1)).get('k');
  $('#pairJoin').hidden = !code;
  $('#pairScan').hidden = !!code;
  $('#pairName').value = store.get('name', guessName());
  $('#pairBtn').onclick = async () => {
    const btn = $('#pairBtn');
    btn.disabled = true;
    $('#pairErr').textContent = '';
    try {
      const r = await fetch('/api/pair', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, name: $('#pairName').value.trim() || guessName(), platform: platform() }),
      });
      const j = await r.json().catch(() => ({}));
      if (r.ok && j.token) {
        token = j.token; store.set('token', token); store.set('name', $('#pairName').value.trim());
        history.replaceState(null, '', location.pathname);
        haptic([10, 40, 10]);
        start();
      } else {
        $('#pairErr').textContent = T(r.status === 429 ? 'busy' : 'bad_code');
        btn.disabled = false; haptic(30);
      }
    } catch {
      $('#pairErr').textContent = T('no_pc'); btn.disabled = false;
    }
  };
}

/* ---------------------------------------------------------------- connection */
function wsUrl() { return (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/ws?t=' + encodeURIComponent(token); }
function connect() {
  clearTimeout(wsTimer);
  try { ws = new WebSocket(wsUrl()); } catch { return retry(); }
  setIslandBase();
  ws.onopen = () => { backoff = 400; };
  ws.onmessage = e => { let m; try { m = JSON.parse(e.data); } catch { return; } onMessage(m); };
  ws.onclose = () => {
    const was = online; online = false; ws = null;
    clearInterval(pingTimer);
    setIslandBase();
    if (was) haptic(20);
    // An unknown token closes the socket at once: check before retrying forever.
    fetch('/api/info', { headers: { 'X-Token': token } }).then(r => r.json()).then(j => {
      if (j && j.app === 'bridgely' && !j.paired) return unpaired();
      retry();
    }).catch(retry);
  };
}
function retry() {
  ws = null; setIslandBase();
  wsTimer = setTimeout(connect, backoff);
  backoff = Math.min(backoff * 1.7, 5000);
}
function send(msg) {
  if (ws && ws.readyState === 1) { ws.send(JSON.stringify(msg)); return true; }
  return false;
}
let reqId = 0;
const pending = new Map();
function request(msg) {
  return new Promise(res => {
    const id = ++reqId; msg.id = id; pending.set(id, res);
    if (!send(msg)) { pending.delete(id); res({ ok: false, error: 'offline' }); }
    setTimeout(() => { if (pending.has(id)) { pending.delete(id); res({ ok: false, error: 'timeout' }); } }, 8000);
  });
}
function unpaired() {
  store.del('token'); token = null;
  if (ws) { ws.onclose = null; ws.close(); }
  location.hash = ''; showPair();
}
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible' && token && !ws) { backoff = 300; connect(); }
});

function onMessage(m) {
  if (m.re && pending.has(m.re)) { pending.get(m.re)(m); pending.delete(m.re); }
  switch (m.t) {
    case 'hello': {
      const first = !pcInfo;
      pcInfo = m.pc; perms = m.perms || {}; device = m.device;
      online = true;
      setAccent(pcInfo.accent);
      $('#pcTitle').textContent = pcInfo.name;
      $('#pcMeta').textContent = pcMetaText();
      $('#setPc').textContent = pcInfo.name; $('#setDev').textContent = device ? device.name : '';
      $('#about').textContent = 'Bridgely ' + (pcInfo.version || '');
      outbox = m.outbox || []; renderOutbox();
      if (m.deck) { deck = m.deck; renderDeck(); }
      monitors = m.monitors || []; renderMonitors();
      features = m.features || {};
      if (m.np) setNowPlaying(m.np);
      setBright(m.bright);
      if (m.clip) setClip(m.clip, false);
      if (m.scheduled !== undefined) { scheduledAt = m.scheduled; updateScheduled(); }
      clearInterval(pingTimer);
      pingTimer = setInterval(() => send({ t: 'ping', ts: Date.now() }), 15000);
      subscribe();
      island.classList.remove('event');
      if (!first) flash(pcInfo.name, { icon: 'check', hold: 1400 }); else setIslandBase();
      break;
    }
    case 'clip': setClip(m, true); break;
    case 'outbox': {
      const before = new Set(outbox.map(o => o.id));
      outbox = m.items || [];
      renderOutbox(m.new);
      if (m.new && !before.has(m.new)) {
        const it = outbox.find(o => o.id === m.new);
        flash(it ? it.name : T('received_file'), { icon: 'down', hold: 3000 });
        haptic([12, 60, 12]);
        if (currentTab !== 'files') $('#filesBadge').hidden = false;
      }
      break;
    }
    case 'text': {
      $('#composeText').value = '';
      setClip({ s: m.s, ts: Date.now() / 1000 }, true, true);
      flash(T('msg_from_pc'), { icon: 'clip', hold: 3000 });
      haptic([12, 60, 12]);
      break;
    }
    case 'stats': renderStats(m); if (m.bright != null) setBright(m.bright); break;
    case 'deck': deck = m.deck; renderDeck(); break;
    case 'np': setNowPlaying(m); break;
    case 'volume': renderVolume(m); break;
    case 'notify': addNotice(m); break;
    case 'link': showLink(m.url); break;
    case 'perms': perms = m.perms || perms; break;
    case 'ring': ring(true); break;
    case 'ring_stop': ring(false); break;
    case 'scheduled': scheduledAt = m.at || null; updateScheduled(); break;
    case 'toast': flash(m.s, { icon: m.icon || 'check' }); break;
    case 'unpaired': unpaired(); break;
    case 'error': if (m.error === 'denied') flash(T('denied'), { icon: 'x', error: true }); break;
  }
}
function pcMetaText() {
  const parts = [];
  if (pcInfo && pcInfo.os) parts.push(pcInfo.os);
  if (lastStats && lastStats.uptime) parts.push(T('uptime') + ' ' + duration(lastStats.uptime));
  return parts.join(' · ');
}
function subscribe() { send({ t: 'sub', topics: currentTab === 'pc' ? ['stats'] : currentTab === 'media' ? ['media'] : [] }); }

/* ---------------------------------------------------------------- tabs & views */
let currentTab = 'files';
const order = ['files', 'clip', 'remote', 'deck', 'media', 'pc'];
function showTab(tab) {
  if (tab === currentTab && $(`.view[data-view="${tab}"]`).classList.contains('on')) return;
  const i0 = order.indexOf(currentTab), i1 = order.indexOf(tab);
  $$('.view').forEach(v => {
    const k = order.indexOf(v.dataset.view);
    v.classList.toggle('on', v.dataset.view === tab);
    v.classList.toggle('before', k < i1);
  });
  $$('#tabbar button').forEach(b => b.classList.toggle('on', b.dataset.tab === tab));
  currentTab = tab;
  store.set('tab', tab);
  if (tab === 'files') $('#filesBadge').hidden = true;
  if (tab === 'clip') $('#clipBadge').hidden = true;
  if (tab === 'remote') requestAnimationFrame(sizePad);
  if (tab === 'pc') requestAnimationFrame(sizeChart);
  if (tab === 'media') send({ t: 'vol', k: 'read' });
  if (tab === 'deck' && $('[data-seg="deck"] .on').dataset.k === 'apps') loadApps();
  onScroll();
  subscribe();
  if (i0 !== i1) haptic(5);
}
$$('#tabbar button').forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));
function onScroll() {
  const v = $('.view.on');
  $('.topbar').classList.toggle('solid', !!v && v.scrollTop > 30);
}
$$('.view').forEach(v => v.addEventListener('scroll', onScroll, { passive: true }));

function initSegments() {
  $$('.segmented').forEach(seg => {
    const btns = $$('button', seg);
    const thumb = $('.seg-thumb', seg);
    const place = () => {
      const on = btns.find(b => b.classList.contains('on')) || btns[0];
      thumb.style.width = on.offsetWidth + 'px';
      thumb.style.transform = `translateX(${on.offsetLeft - 2}px)`;
    };
    seg._place = place;
    btns.forEach(b => b.addEventListener('click', () => {
      btns.forEach(x => x.classList.toggle('on', x === b));
      place(); haptic(5);
      const name = seg.dataset.seg;
      if (name === 'theme') { store.set('theme', b.dataset.k); applyTheme(); return; }
      if (name === 'screen') { setScreenMode(b.dataset.k); return; }
      if (name === 'lang') { lang = b.dataset.k; store.set('lang', lang); applyStrings(); requestAnimationFrame(() => $$('.segmented').forEach(s => s._place && s._place())); return; }
      const view = seg.closest('.view');
      if (view) $$('.pane', view).forEach(p => { p.hidden = p.dataset.pane !== b.dataset.k; });
      if (b.dataset.k === 'pad') requestAnimationFrame(sizePad);
      if (b.dataset.k === 'kbd') setTimeout(() => $('#liveKbd').focus(), 250);
      if (b.dataset.k === 'tablet') requestAnimationFrame(sizeTablet);
      if (b.dataset.k === 'apps') loadApps();
    }));
    new ResizeObserver(place).observe(seg);
  });
}

/* ---------------------------------------------------------------- sheets */
function openSheet(el) {
  $('#scrim').classList.add('on'); el.classList.add('on');
  requestAnimationFrame(() => $$('.segmented', el).forEach(s => s._place && s._place()));
}
function closeSheets() { $('#scrim').classList.remove('on'); $$('.sheet.on').forEach(s => { s.classList.remove('on'); s.style.transform = ''; }); }
$('#scrim').addEventListener('click', closeSheets);
$$('[data-close]').forEach(b => b.addEventListener('click', closeSheets));
$$('.sheet').forEach(sh => { // drag down to dismiss
  let y0 = null, dy = 0;
  sh.addEventListener('touchstart', e => { if (sh.scrollTop <= 0 && !e.target.closest('.hold,input')) { y0 = e.touches[0].clientY; dy = 0; } }, { passive: true });
  sh.addEventListener('touchmove', e => {
    if (y0 === null) return;
    dy = Math.max(0, e.touches[0].clientY - y0);
    if (dy > 4) { sh.classList.add('dragging'); sh.style.transform = `translateY(${dy}px)`; }
  }, { passive: true });
  sh.addEventListener('touchend', () => {
    if (y0 === null) return;
    sh.classList.remove('dragging'); y0 = null;
    if (dy > 110) closeSheets(); else sh.style.transform = '';
  });
});

/* ---------------------------------------------------------------- helpers */
function bytes(n) {
  if (n == null) return '';
  const u = ['B', 'KB', 'MB', 'GB', 'TB']; let i = 0;
  while (n >= 1024 && i < u.length - 1) { n /= 1024; i++; }
  return (i ? n.toFixed(n < 10 ? 1 : 0) : n) + ' ' + u[i];
}
function ago(ts) {
  const s = Date.now() / 1000 - ts;
  if (s < 50) return T('just_now');
  if (s < 3600) return Math.round(s / 60) + ' ' + T('min_ago');
  if (s < 86400) return Math.round(s / 3600) + ' ' + T('hour_ago');
  return new Date(ts * 1000).toLocaleDateString(lang);
}
function duration(sec) {
  const d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60);
  if (d) return lang === 'tr' ? `${d} g ${h} sa` : `${d}d ${h}h`;
  if (h) return lang === 'tr' ? `${h} sa ${m} dk` : `${h}h ${m}m`;
  return lang === 'tr' ? `${m} dk` : `${m}m`;
}
function ftype(name) {
  const ext = (name.split('.').pop() || '').toLowerCase();
  const kinds = { img: 'jpg jpeg png gif webp heic heif bmp svg', vid: 'mp4 mov mkv avi webm m4v', aud: 'mp3 wav m4a flac ogg aac',
    pdf: 'pdf', doc: 'doc docx txt rtf odt xls xlsx csv ppt pptx md', zip: 'zip rar 7z tar gz' };
  for (const [k, list] of Object.entries(kinds)) if (list.split(' ').includes(ext)) return { cls: k, label: ext.slice(0, 4).toUpperCase() };
  return { cls: '', label: (ext || '?').slice(0, 4).toUpperCase() };
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text).then(() => true, () => legacyCopy(text));
  return Promise.resolve(legacyCopy(text));
}
function legacyCopy(text) { // works over plain http on the LAN
  const ta = document.createElement('textarea');
  ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:-1000px;opacity:0';
  document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, text.length);
  let ok = false; try { ok = document.execCommand('copy'); } catch {}
  ta.remove(); return ok;
}
const isUrl = s => /^https?:\/\/\S+$/i.test((s || '').trim());

/* ---------------------------------------------------------------- files: upload */
const queue = [];
let uploading = 0;
function fileKey(f) {
  let h1 = 0x811c9dc5, h2 = 0x01000193;
  const str = `${f.name}|${f.size}|${f.lastModified}`;
  for (let i = 0; i < str.length; i++) { const c = str.charCodeAt(i); h1 = Math.imul(h1 ^ c, 16777619); h2 = Math.imul(h2 + c, 2654435761); }
  return 'k' + (h1 >>> 0).toString(16).padStart(8, '0') + (h2 >>> 0).toString(16).padStart(8, '0') + f.size.toString(36);
}
function addUploads(files, opts = {}) {
  if (!files || !files.length) return;
  if (perms.files === false) return flash(T('denied'), { icon: 'x', error: true });
  for (const f of files) {
    const item = { id: Math.random().toString(36).slice(2, 10), key: fileKey(f), file: f, done: 0, state: 'waiting', el: null,
      xhr: null, speed: 0, tries: 0, folder: opts.folder || '' };
    queue.push(item); renderUpload(item);
  }
  $('#uploads').hidden = false;
  pump();
}
$('#pickMedia').addEventListener('change', e => { addUploads(e.target.files); e.target.value = ''; });
$('#pickFile').addEventListener('change', e => { addUploads(e.target.files); e.target.value = ''; });
$('#pickCamera').addEventListener('change', e => { addUploads(e.target.files); e.target.value = ''; });
$('#pickBackup').addEventListener('change', async e => {
  const files = [...e.target.files]; e.target.value = '';
  if (!files.length) return;
  flash(T('backup_check'), { icon: 'backup', hold: 0 });
  let done = [];
  try {
    const r = await fetch('/api/upload/check', { method: 'POST', headers: { 'X-Token': token, 'Content-Type': 'application/json' },
      body: JSON.stringify({ keys: files.map(fileKey) }) });
    done = (await r.json()).done || [];
  } catch {}
  const todo = files.filter(f => !done.includes(fileKey(f)));
  if (!todo.length) return flash(T('backup_none'), { icon: 'check' });
  flash(T('backup_n', { n: todo.length, m: files.length - todo.length }), { icon: 'backup' });
  addUploads(todo, { folder: 'backup' });
});

function renderUpload(it) {
  if (!it.el) {
    it.el = document.createElement('div');
    it.el.className = 'xfer';
    const ft = ftype(it.file.name);
    it.el.innerHTML = `<div class="ftype ${ft.cls}">${esc(ft.label)}</div>
      <div class="xfer-main"><div class="xfer-name">${esc(it.file.name)}</div><div class="xfer-sub"></div><div class="bar"><i></i></div></div>
      <button class="xfer-act" aria-label="cancel"><svg><use href="#i-x"/></svg></button>`;
    if (ft.cls === 'img' && it.file.size < 25e6) {
      const img = new Image(); img.src = URL.createObjectURL(it.file); img.onload = () => URL.revokeObjectURL(img.src);
      $('.ftype', it.el).appendChild(img);
    }
    $('.xfer-act', it.el).addEventListener('click', () => {
      if (it.state === 'done' || it.state === 'failed') { it.el.remove(); return tidyUploads(); }
      it.state = 'failed'; it.cancelled = true; if (it.xhr) it.xhr.abort(); renderUpload(it); pump();
    });
    $('#uploads').prepend(it.el);
  }
  const pct = it.file.size ? it.done / it.file.size : (it.state === 'done' ? 1 : 0);
  $('.bar i', it.el).style.width = (pct * 100).toFixed(1) + '%';
  let sub = '';
  if (it.state === 'waiting') sub = (it.tries ? T('resuming') : T('waiting')) + '   ' + bytes(it.file.size);
  else if (it.state === 'active') {
    const left = it.speed > 0 ? (it.file.size - it.done) / it.speed : 0;
    sub = `${bytes(it.done)} / ${bytes(it.file.size)}   ${bytes(it.speed)}/s` + (left > 2 ? `   ${Math.ceil(left)} sn` : '');
  } else if (it.state === 'done') sub = T('sent') + '   ' + bytes(it.file.size);
  else sub = T('failed');
  $('.xfer-sub', it.el).textContent = sub;
  it.el.classList.toggle('done', it.state === 'done');
  it.el.classList.toggle('failed', it.state === 'failed');
  $('.xfer-act use', it.el).setAttribute('href', it.state === 'done' ? '#i-check' : '#i-x');
}
function tidyUploads() { if (!$('#uploads').children.length) $('#uploads').hidden = true; }
function pump() {
  while (uploading < 2) {
    const it = queue.find(q => q.state === 'waiting');
    if (!it) break;
    upload(it);
  }
  const active = queue.filter(q => q.state === 'active' || q.state === 'waiting');
  if (active.length) {
    const tot = active.reduce((a, q) => a + q.file.size, 0) || 1;
    const done = active.reduce((a, q) => a + q.done, 0);
    flash(`${T('sending')}  ${active.length > 1 ? active.length + ' ' + T('items') : active[0].file.name}`, { icon: 'up', progress: done / tot, hold: 0 });
  }
}
async function upload(it) {
  uploading++; it.state = 'active'; renderUpload(it);
  let offset = 0;
  try { // ask where to continue from: a cut-off upload resumes instead of starting again
    const r = await fetch('/api/upload?key=' + it.key, { headers: { 'X-Token': token } });
    const j = await r.json();
    if (j.done) return finish(it, true);
    offset = j.offset || 0;
  } catch {}
  it.done = offset;
  const xhr = new XMLHttpRequest(); it.xhr = xhr;
  xhr.open('POST', '/api/upload');
  xhr.setRequestHeader('X-Token', token);
  xhr.setRequestHeader('X-Name', encodeURIComponent(it.file.name));
  xhr.setRequestHeader('X-Upload-Id', it.id);
  xhr.setRequestHeader('X-Key', it.key);
  xhr.setRequestHeader('X-Offset', String(offset));
  xhr.setRequestHeader('X-Total', String(it.file.size));
  if (it.folder) xhr.setRequestHeader('X-Folder', it.folder);
  let lastT = performance.now(), lastB = 0;
  xhr.upload.onprogress = e => {
    it.done = offset + e.loaded;
    const now = performance.now();
    if (now - lastT > 400) { const inst = (e.loaded - lastB) / ((now - lastT) / 1000); it.speed = it.speed ? it.speed * .6 + inst * .4 : inst; lastT = now; lastB = e.loaded; }
    renderUpload(it); pump();
  };
  xhr.onload = () => {
    if (xhr.status === 200) return finish(it, true);
    if (xhr.status === 409) return retry(it, 0);
    finish(it, false);
  };
  xhr.onerror = () => retry(it, 1);
  xhr.onabort = () => finish(it, false);
  xhr.send(offset ? it.file.slice(offset) : it.file);
}
function retry(it, wait) {
  uploading--;
  if (it.cancelled || ++it.tries > 8) return finish(it, false, true);
  it.state = 'waiting'; renderUpload(it);
  setTimeout(pump, wait ? Math.min(8000, 600 * it.tries) : 50);
}
function finish(it, ok, counted) {
  if (!counted) uploading--;
  if (it.state !== 'failed' || ok) it.state = ok ? 'done' : 'failed';
  if (ok) it.done = it.file.size;
  renderUpload(it);
  const left = queue.filter(q => q.state === 'active' || q.state === 'waiting');
  if (!left.length) {
    const failed = queue.filter(q => q.state === 'failed' && !q.cancelled).length;
    flash(failed ? T('failed') : T('sent'), { icon: failed ? 'x' : 'check', error: !!failed });
    haptic(failed ? 40 : [10, 50, 10]);
    queue.length = 0;
    setTimeout(() => $$('#uploads .xfer.done').forEach(el => { el.style.transition = 'opacity .4s'; el.style.opacity = '0'; setTimeout(() => { el.remove(); tidyUploads(); }, 400); }), 6000);
  }
  pump();
}
function uploadBlob(blob, name) { // a file made on the phone (the scanned PDF)
  addUploads([new File([blob], name, { type: blob.type, lastModified: Date.now() })]);
}

/* ---------------------------------------------------------------- files: from PC */
function renderOutbox(fresh) {
  const box = $('#outbox');
  if (!box) return;
  box.innerHTML = '';
  for (const o of outbox) {
    const ft = ftype(o.name);
    const a = document.createElement('a');
    a.className = 'file-row' + (o.id === fresh ? ' fresh' : '');
    a.href = `/api/file/${o.id}?t=${encodeURIComponent(token || '')}`;
    a.setAttribute('download', o.name);
    a.innerHTML = `<div class="ftype ${ft.cls}">${esc(ft.label)}</div>
      <div class="file-main"><div class="file-name">${esc(o.name)}</div><div class="file-sub">${bytes(o.size)}   ${ago(o.added)}</div></div>
      <span class="dl"><svg><use href="#i-down"/></svg></span>`;
    a.addEventListener('click', () => { haptic(8); seenOutbox.add(o.id); store.set('seen', [...seenOutbox].slice(-200)); });
    box.appendChild(a);
  }
  box.hidden = !outbox.length;
  $('#outboxEmpty').hidden = !!outbox.length;
  $('#outboxCount').textContent = outbox.length ? outbox.length : '';
}

/* ---------------------------------------------------------------- clipboard */
function setClip(c, live, fromText) {
  if (!c || !c.s) return;
  if (lastClip && lastClip.s === c.s && !fromText) return;
  lastClip = c;
  clipHistory = [c, ...clipHistory.filter(h => h.s !== c.s)].slice(0, 25);
  renderClip();
  if (live) {
    $('#pcClipCard').classList.remove('flash'); void $('#pcClipCard').offsetWidth; $('#pcClipCard').classList.add('flash');
    if (currentTab !== 'clip') $('#clipBadge').hidden = false;
    if (!fromText && currentTab === 'clip') flash(T('pc_copied'), { icon: 'clip', hold: 1500 });
  }
}
function clipKind(s) {
  if (isUrl(s)) return ['link', T('link')];
  if (/[{};]\s*$|^\s*(def|class|function|const|let|import|#include|public|SELECT)\b/m.test(s)) return ['kbd', T('code')];
  return ['type', T('text')];
}
function renderClip() {
  const t = $('#pcClipText');
  if (!t) return;
  if (lastClip) {
    t.textContent = lastClip.s; t.classList.remove('empty-clip');
    t.classList.toggle('mono', clipKind(lastClip.s)[0] === 'kbd');
    $('#pcClipTime').textContent = ago(lastClip.ts);
    $('#openPcClip').hidden = !isUrl(lastClip.s);
  } else {
    t.textContent = T('nothing_copied'); t.classList.add('empty-clip'); $('#openPcClip').hidden = true;
  }
  $('#copyPcClip').disabled = !lastClip;
  const h = $('#clipHistory');
  h.innerHTML = '';
  for (const c of clipHistory.slice(1)) {
    const [icon, label] = clipKind(c.s);
    const b = document.createElement('button');
    b.className = 'clip-row';
    b.innerHTML = `<span class="clip-kind"><svg><use href="#i-${icon === 'link' ? 'link' : icon}"/></svg></span>
      <span class="clip-body"><span class="clip-line"></span><span class="clip-meta">${esc(label)}   ${ago(c.ts)}</span></span>
      <span class="copied-tag">${esc(T('copied'))}</span>`;
    $('.clip-line', b).textContent = c.s.replace(/\s+/g, ' ').slice(0, 200);
    $('.clip-line', b).style.display = 'block';
    $('.clip-meta', b).style.display = 'block';
    b.addEventListener('click', async () => {
      await copyText(c.s); haptic(10);
      b.classList.add('copied'); setTimeout(() => b.classList.remove('copied'), 1400);
    });
    h.appendChild(b);
  }
  h.hidden = clipHistory.length < 2;
  $('#clipEmpty').hidden = clipHistory.length >= 2;
}
$('#copyPcClip').addEventListener('click', async () => {
  if (!lastClip) return;
  const ok = await copyText(lastClip.s);
  haptic(10); flash(ok ? T('copied_to_phone') : T('failed'), { icon: ok ? 'copy' : 'x', error: !ok });
});
$('#openPcClip').addEventListener('click', () => { if (lastClip) window.open(lastClip.s.trim(), '_blank'); });
const compose = $('#composeText');
compose.addEventListener('input', () => { $('#openOnPc').hidden = !isUrl(compose.value); });
async function sendCompose(mode) {
  const s = compose.value;
  if (!s.trim()) { compose.focus(); return; }
  const r = await request(mode === 'open' ? { t: 'open', url: s.trim() } : { t: 'clip', s, mode });
  if (r.ok) {
    haptic([8, 40, 8]);
    flash(T(mode === 'set' ? 'on_pc_clipboard' : mode === 'type' ? 'typed' : 'opened'), { icon: mode === 'open' ? 'link' : 'check' });
    compose.value = ''; $('#openOnPc').hidden = true; compose.blur();
  } else flash(r.error === 'denied' ? T('denied') : T('failed'), { icon: 'x', error: true });
}
$('#toClipboard').addEventListener('click', () => sendCompose('set'));
$('#typeAtCursor').addEventListener('click', () => sendCompose('type'));
$('#openOnPc').addEventListener('click', () => sendCompose('open'));
if (navigator.clipboard && navigator.clipboard.readText && window.isSecureContext) {
  $('#pasteBtn').hidden = false;
  $('#pasteBtn').addEventListener('click', async () => {
    try { compose.value = await navigator.clipboard.readText(); compose.dispatchEvent(new Event('input')); } catch {}
  });
}

/* ---------------------------------------------------------------- touchpad */
const pad = $('#pad'), padCv = $('#padCanvas'), pctx = padCv.getContext('2d');
let trail = [], acc = { x: 0, y: 0, sy: 0, sx: 0 }, rafOn = false;
function sizePad() {
  const r = pad.getBoundingClientRect(), d = devicePixelRatio || 1;
  padCv.width = r.width * d; padCv.height = r.height * d; pctx.setTransform(d, 0, 0, d, 0, 0);
}
const pointers = new Map();
let gesture = null; // {kind, t0, moved, maxPointers}
let lastTapEnd = 0, dragging = false, holdTimer = null;
function loop() {
  const mx = Math.trunc(acc.x), my = Math.trunc(acc.y);
  if (mx || my) { send({ t: 'move', dx: mx, dy: my }); acc.x -= mx; acc.y -= my; }
  const sy = Math.trunc(acc.sy), sx = Math.trunc(acc.sx);
  if (sy || sx) { send({ t: 'scroll', dy: sy, dx: sx }); acc.sy -= sy; acc.sx -= sx; }
  drawTrail();
  if (pointers.size || trail.length || Math.abs(acc.x) >= 1 || Math.abs(acc.y) >= 1) requestAnimationFrame(loop); else rafOn = false;
}
function kick() { if (!rafOn) { rafOn = true; requestAnimationFrame(loop); } }
function drawTrail() {
  const w = padCv.width / (devicePixelRatio || 1), h = padCv.height / (devicePixelRatio || 1);
  pctx.clearRect(0, 0, w, h);
  const now = performance.now();
  trail = trail.filter(p => now - p.t < 420);
  const accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#4cc2ff';
  for (const p of trail) {
    const k = 1 - (now - p.t) / 420;
    pctx.globalAlpha = k * 0.55;
    pctx.fillStyle = accent;
    pctx.beginPath(); pctx.arc(p.x, p.y, 4 + 16 * k, 0, Math.PI * 2); pctx.fill();
  }
  for (const p of pointers.values()) {
    pctx.globalAlpha = 0.18; pctx.fillStyle = accent;
    pctx.beginPath(); pctx.arc(p.x, p.y, 34, 0, Math.PI * 2); pctx.fill();
    pctx.globalAlpha = 0.9;
    pctx.beginPath(); pctx.arc(p.x, p.y, 9, 0, Math.PI * 2); pctx.fill();
  }
  pctx.globalAlpha = 1;
}
function local(e) { const r = pad.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
pad.addEventListener('pointerdown', e => {
  pad.setPointerCapture(e.pointerId);
  pad.classList.add('used');
  const p = local(e);
  pointers.set(e.pointerId, { ...p, sx: p.x, sy: p.y });
  if (pointers.size === 1) {
    gesture = { t0: performance.now(), moved: 0, maxPointers: 1 };
    if (performance.now() - lastTapEnd < 280) { // double-tap and hold: drag
      clearTimeout(holdTimer);
      holdTimer = setTimeout(() => { dragging = true; send({ t: 'button', b: 'left', down: true }); haptic(15); }, 90);
    }
  } else if (gesture) gesture.maxPointers = Math.max(gesture.maxPointers, pointers.size);
  kick();
});
pad.addEventListener('pointermove', e => {
  const p = pointers.get(e.pointerId);
  if (!p) return;
  const q = local(e);
  const dx = q.x - p.x, dy = q.y - p.y;
  p.x = q.x; p.y = q.y;
  if (gesture) gesture.moved += Math.hypot(dx, dy);
  trail.push({ x: q.x, y: q.y, t: performance.now() });
  if (pointers.size === 1) {
    const v = Math.hypot(dx, dy);
    const gain = settings.speed * (1 + Math.min(v / 9, 2.2)); // pointer acceleration
    acc.x += dx * gain; acc.y += dy * gain;
  } else if (pointers.size === 2) {
    // Wheel units (120 per notch). Natural: content follows the fingers, like on the phone itself.
    acc.sy += dy * 4 * (settings.natural ? 1 : -1);
    acc.sx += dx * 3 * (settings.natural ? -1 : 1);
  }
  kick();
});
function endPointer(e) {
  if (!pointers.has(e.pointerId)) return;
  pointers.delete(e.pointerId);
  clearTimeout(holdTimer);
  if (pointers.size) return;
  const g = gesture; gesture = null;
  if (dragging) { dragging = false; send({ t: 'button', b: 'left', down: false }); return; }
  if (!g) return;
  const dt = performance.now() - g.t0;
  if (dt < 260 && g.moved < 14) {
    const b = g.maxPointers >= 3 ? 'middle' : g.maxPointers === 2 ? 'right' : 'left';
    send({ t: 'click', b }); haptic(b === 'left' ? 6 : 12);
    if (b === 'left') lastTapEnd = performance.now();
  }
}
pad.addEventListener('pointerup', endPointer);
pad.addEventListener('pointercancel', endPointer);
pad.addEventListener('contextmenu', e => e.preventDefault());
$$('.mbtn').forEach(b => {
  const btn = b.dataset.mb;
  b.addEventListener('pointerdown', e => { e.preventDefault(); b.classList.add('down'); send({ t: 'button', b: btn, down: true }); haptic(8); });
  const up = () => { if (!b.classList.contains('down')) return; b.classList.remove('down'); send({ t: 'button', b: btn, down: false }); };
  b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('pointerleave', up);
  b.addEventListener('contextmenu', e => e.preventDefault());
});

/* ---------------------------------------------------------------- live keyboard */
const kbd = $('#liveKbd');
const SENT = '​​';
let prevVal = SENT;
const mods = new Set();
kbd.value = SENT;
function sendKey(k) {
  if (mods.size) { send({ t: 'combo', k: [...mods, k] }); clearMods(); }
  else send({ t: 'key', k });
}
function clearMods() { mods.clear(); $$('.mod').forEach(m => m.classList.remove('on')); }
kbd.addEventListener('input', () => {
  const v = kbd.value;
  let p = 0;
  while (p < prevVal.length && p < v.length && prevVal[p] === v[p]) p++;
  const removed = prevVal.length - p;
  const added = v.slice(p).replace(/​/g, '');
  for (let i = 0; i < removed; i++) send({ t: 'key', k: 'backspace' });
  if (added) {
    if (mods.size && added.length === 1 && /[a-z0-9]/i.test(added)) { send({ t: 'combo', k: [...mods, added.toLowerCase()] }); clearMods(); }
    else send({ t: 'text', s: added });
  }
  prevVal = v;
  if (!v.startsWith(SENT) || v.length > 400) { // keep a cushion so backspace on an "empty" field still works
    const keep = v.replace(/​/g, '').slice(-200);
    kbd.value = SENT + keep; prevVal = kbd.value;
  }
});
$$('.mod').forEach(m => m.addEventListener('click', () => {
  const k = m.dataset.mod;
  mods.has(k) ? mods.delete(k) : mods.add(k);
  m.classList.toggle('on', mods.has(k)); haptic(6);
}));
$$('.kk').forEach(b => {
  let rep = null;
  const fire = () => { sendKey(b.dataset.key); b.classList.add('hit'); setTimeout(() => b.classList.remove('hit'), 120); };
  b.addEventListener('pointerdown', e => {
    e.preventDefault(); fire(); haptic(5);
    if (['backspace', 'delete', 'left', 'right', 'up', 'down'].includes(b.dataset.key)) {
      rep = setTimeout(function r() { fire(); rep = setTimeout(r, 70); }, 420);
    }
  });
  const stop = () => clearTimeout(rep);
  b.addEventListener('pointerup', stop); b.addEventListener('pointerleave', stop); b.addEventListener('pointercancel', stop);
});

/* ---------------------------------------------------------------- media & slides */
let playing = false, eqTimer = null;
$$('[data-media]').forEach(b => {
  let rep = null;
  const fire = () => {
    send({ t: 'media', k: b.dataset.media });
    if (b.dataset.media === 'play') {
      playing = !playing;
      $('#playBtn').classList.toggle('playing', playing);
      $('#eq').classList.toggle('on', playing);
    } else if (b.dataset.media === 'next' || b.dataset.media === 'prev') {
      playing = true; $('#playBtn').classList.add('playing'); $('#eq').classList.add('on');
    } else {
      const eq = $('#eq'); eq.classList.add('on'); clearTimeout(eqTimer);
      if (!playing) eqTimer = setTimeout(() => eq.classList.remove('on'), 900);
    }
    b.classList.add('hit'); setTimeout(() => b.classList.remove('hit'), 140);
  };
  b.addEventListener('pointerdown', e => {
    e.preventDefault(); fire(); haptic(8);
    if (b.hasAttribute('data-repeat')) rep = setTimeout(function r() { fire(); rep = setTimeout(r, 110); }, 450);
  });
  const stop = () => clearTimeout(rep);
  b.addEventListener('pointerup', stop); b.addEventListener('pointerleave', stop); b.addEventListener('pointercancel', stop);
});
let slideT0 = null, slideTick = null;
function slideClock() {
  const s = slideT0 ? Math.floor((Date.now() - slideT0) / 1000) : 0;
  $('#slideTime').textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}
$$('.slides [data-key]').forEach(b => b.addEventListener('click', () => {
  send({ t: 'key', k: b.dataset.key }); haptic(b.classList.contains('slide-btn') ? 14 : 8);
  if (b.dataset.key === 'f5' || (!slideT0 && b.classList.contains('slide-btn'))) {
    if (!slideT0) { slideT0 = Date.now(); slideTick = setInterval(slideClock, 1000); }
  }
}));
$('#slideReset').addEventListener('click', () => { slideT0 = null; clearInterval(slideTick); slideClock(); });

/* ---------------------------------------------------------------- PC status */
let lastStats = null;
const net = [];
function setGauge(name, pct, label) {
  const g = $(`.gauge[data-g="${name}"]`);
  if (!g) return;
  if (pct == null) { g.hidden = name === 'battery'; return; }
  g.hidden = false;
  $('.g-val', g).style.strokeDashoffset = (113.1 * (1 - Math.min(100, pct) / 100)).toFixed(1);
  $('b', g).textContent = label;
  g.classList.toggle('warn', name !== 'battery' && pct >= 75 && pct < 90);
  g.classList.toggle('hot', name !== 'battery' ? pct >= 90 : pct <= 15);
}
function renderStats(s) {
  lastStats = s;
  setGauge('cpu', s.cpu, s.cpu != null ? Math.round(s.cpu) + '%' : '–');
  setGauge('ram', s.ram, s.ram != null ? Math.round(s.ram) + '%' : '–');
  setGauge('disk', s.disk, s.disk != null ? Math.round(s.disk) + '%' : '–');
  setGauge('battery', s.battery, s.battery != null ? s.battery + '%' : '–');
  $('.gauges').style.gridTemplateColumns = `repeat(${s.battery != null ? 4 : 3}, 1fr)`;
  if (s.down != null) {
    net.push([s.down, s.up]); if (net.length > 40) net.shift();
    $('#netDown').textContent = bytes(s.down) + '/s'; $('#netUp').textContent = bytes(s.up) + '/s';
    drawChart();
  }
  $('#pcMeta').textContent = pcMetaText();
}
const chart = $('#netChart');
function sizeChart() {
  const d = devicePixelRatio || 1, w = chart.getBoundingClientRect().width;
  chart.width = w * d; chart.height = 70 * d; drawChart();
}
function drawChart() {
  const c = chart.getContext('2d'), d = devicePixelRatio || 1, w = chart.width / d, h = chart.height / d;
  if (!w) return;
  c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h);
  const max = Math.max(32 * 1024, ...net.map(p => Math.max(p[0], p[1]))) * 1.15;
  const css = getComputedStyle(document.documentElement);
  const series = [[0, css.getPropertyValue('--accent').trim()], [1, css.getPropertyValue('--text-3').trim()]];
  for (const [k, col] of series) {
    if (net.length < 2) break;
    c.beginPath();
    net.forEach((p, i) => {
      const x = w - (net.length - 1 - i) * (w / 39), y = h - 3 - (p[k] / max) * (h - 8);
      i ? c.lineTo(x, y) : c.moveTo(x, y);
    });
    c.strokeStyle = col; c.lineWidth = 2; c.lineJoin = 'round'; c.stroke();
    if (k === 0) {
      c.lineTo(w, h); c.lineTo(w - (net.length - 1) * (w / 39), h); c.closePath();
      const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, col); gr.addColorStop(1, 'transparent');
      c.globalAlpha = .22; c.fillStyle = gr; c.fill(); c.globalAlpha = 1;
    }
  }
}
window.addEventListener('resize', () => { if (currentTab === 'pc') sizeChart(); if (currentTab === 'remote') sizePad(); });

/* ---------------------------------------------------------------- screen */
let screenOn = false, screenMode = 'watch';
function renderMonitors() {
  for (const box of [$('#pcMons'), $('#tabletMons')]) {
    box.innerHTML = '';
    if (monitors.length < 2) continue;
    monitors.forEach((m, i) => {
      const b = document.createElement('button');
      b.className = 'chip' + (i === monIndex ? ' on' : '');
      b.textContent = `${m.name}  ${m.w}×${m.h}`;
      b.addEventListener('click', () => { monIndex = i; store.set('mon', i); renderMonitors(); sizeTablet(); haptic(5); });
      box.appendChild(b);
    });
  }
  if (monIndex >= monitors.length) monIndex = 0;
}
function streamUrl() {
  const w = Math.min(2560, Math.round(screen.width * (devicePixelRatio || 1) * 1.4));
  return `/api/stream?t=${encodeURIComponent(token)}&q=55&w=${w}&fps=8&mon=${monIndex}&_=${Date.now()}`;
}
function openScreen() {
  if (perms.screen === false) return flash(T('denied'), { icon: 'x', error: true });
  $('#screenView').hidden = false; screenOn = true;
  const img = $('#screenImg');
  img.onerror = () => { if (screenOn) setTimeout(() => { if (screenOn) img.src = streamUrl(); }, 1500); };
  img.src = streamUrl();
  setScreenMode(screenMode);
  haptic(8);
}
function closeScreen() { screenOn = false; $('#screenImg').src = ''; $('#screenView').hidden = true; }
function setScreenMode(m) {
  screenMode = m;
  $('#screenView').classList.toggle('control', m === 'control');
  $('#screenTools').hidden = m !== 'control';
  $('#screenHint').textContent = m === 'control'
    ? (lang === 'tr' ? 'Dokun: tıkla · Basılı tut: sağ tık · Sürükle: sürükle-bırak' : 'Tap: click · Hold: right click · Drag: drag')
    : T('screen_hint');
  $$('[data-seg="screen"] button').forEach(b => b.classList.toggle('on', b.dataset.k === m));
  const seg = $('[data-seg="screen"]'); if (seg._place) seg._place();
}
$('#watchScreen').addEventListener('click', openScreen);
$('#screenClose').addEventListener('click', closeScreen);
$('#saveShot').addEventListener('click', () => {
  if (perms.screen === false) return flash(T('denied'), { icon: 'x', error: true });
  const a = document.createElement('a');
  const stamp = new Date().toISOString().slice(0, 19).replace(/[T:]/g, '-');
  a.href = `/api/screen?t=${encodeURIComponent(token)}&q=92&w=3840&mon=${monIndex}&_=${Date.now()}`;
  a.download = `ekran-${stamp}.jpg`;
  document.body.appendChild(a); a.click(); a.remove();
  flash(T('shot_saved'), { icon: 'camera' }); haptic(10);
});
(() => { // control the PC by touching its picture
  const img = $('#screenImg'), fx = $('#screenFx');
  let down = null, rightNext = false, holdT = null, raf = null, last = null;
  const pos = e => { const r = img.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height }; };
  const mark = (e, big) => {
    const r = img.getBoundingClientRect(), host = $('#screenScroll').getBoundingClientRect();
    const dot = document.createElement('i');
    dot.style.cssText = `position:absolute;left:${e.clientX - host.left - 18}px;top:${e.clientY - host.top - 18}px;width:36px;height:36px;border-radius:50%;
      border:2.5px solid var(--accent);pointer-events:none;animation:ripple .5s ease-out forwards;${big ? 'background:color-mix(in srgb,var(--accent) 30%,transparent)' : ''}`;
    $('#screenScroll').appendChild(dot); setTimeout(() => dot.remove(), 550); void r;
  };
  img.addEventListener('pointerdown', e => {
    if (screenMode !== 'control') return;
    e.preventDefault(); img.setPointerCapture(e.pointerId);
    down = { ...pos(e), cx: e.clientX, cy: e.clientY, moved: false, dragging: false, t: performance.now() };
    holdT = setTimeout(() => { if (down && !down.moved) { send({ t: 'abs', ...pos(e), mon: monIndex, a: 'right' }); haptic(20); mark(e, true); down = null; } }, 520);
  });
  img.addEventListener('pointermove', e => {
    if (!down || screenMode !== 'control') return;
    if (!down.moved && Math.hypot(e.clientX - down.cx, e.clientY - down.cy) > 10) {
      down.moved = true; clearTimeout(holdT);
      down.dragging = true; send({ t: 'abs', x: down.x, y: down.y, mon: monIndex, a: 'down' }); haptic(8);
    }
    if (down.dragging) {
      last = pos(e);
      if (!raf) raf = requestAnimationFrame(() => { raf = null; if (last) send({ t: 'abs', ...last, mon: monIndex, a: 'move' }); });
    }
  });
  const up = e => {
    clearTimeout(holdT);
    if (!down) return;
    const p = pos(e);
    if (down.dragging) send({ t: 'abs', ...p, mon: monIndex, a: 'up' });
    else { send({ t: 'abs', ...p, mon: monIndex, a: rightNext ? 'right' : 'click' }); rightNext = false; $('#scrRight').classList.remove('on'); haptic(6); mark(e); }
    down = null;
  };
  img.addEventListener('pointerup', up); img.addEventListener('pointercancel', () => { clearTimeout(holdT); down = null; });
  img.addEventListener('contextmenu', e => e.preventDefault());
  $('#scrRight').addEventListener('click', () => { rightNext = !rightNext; $('#scrRight').classList.toggle('on', rightNext); });
  $$('[data-sk]').forEach(b => b.addEventListener('click', () => { send({ t: 'key', k: b.dataset.sk }); haptic(6); }));
  $('#scrKbd').addEventListener('click', () => $('#scrInput').focus());
  attachLiveInput($('#scrInput'));
  void fx;
})();

/* ---------------------------------------------------------------- power */
let powerKind = null, powerDelay = 0;
const POWER = {
  lock: { icon: 'lock', color: '#636366', instant: true },
  monitor: { icon: 'screenoff', color: '#636366', instant: true },
  sleep: { icon: 'moon', color: '#5e5ce6', title: 'sleep_t', sub: 'sleep_sub' },
  restart: { icon: 'restart', color: '#ff9f0a', title: 'restart_t', sub: 'restart_sub' },
  shutdown: { icon: 'power', color: '#ff453a', title: 'shutdown_t', sub: 'shutdown_sub', timer: true },
};
$$('[data-power]').forEach(b => b.addEventListener('click', async () => {
  const k = b.dataset.power, P = POWER[k];
  if (perms.power === false) return flash(T('denied'), { icon: 'x', error: true });
  haptic(8);
  if (P.instant) {
    const r = await request({ t: 'power', k });
    flash(r.ok ? T(k === 'lock' ? 'locked' : 'monitor_off') : T(r.error === 'denied' ? 'denied' : 'failed'), { icon: r.ok ? P.icon : 'x', error: !r.ok });
    return;
  }
  powerKind = k; powerDelay = 0;
  $('#psIcon').style.background = P.color;
  $('#psIcon use').setAttribute('href', '#i-' + P.icon);
  $('#psTitle').textContent = T(P.title); $('#psSub').textContent = T(P.sub);
  $('#psChips').hidden = !P.timer;
  $$('#psChips .chip').forEach(c => c.classList.toggle('on', c.dataset.delay === '0'));
  $('.hold-ring').style.stroke = P.color; $('.hold-label').style.background = P.color;
  openSheet($('#powerSheet'));
}));
$$('#psChips .chip').forEach(c => c.addEventListener('click', () => {
  powerDelay = +c.dataset.delay; $$('#psChips .chip').forEach(x => x.classList.toggle('on', x === c)); haptic(5);
}));
(() => {
  const hold = $('#holdBtn');
  let timer = null, buzz = null;
  const cancel = () => { clearTimeout(timer); clearInterval(buzz); hold.classList.remove('holding'); };
  hold.addEventListener('pointerdown', e => {
    e.preventDefault(); hold.setPointerCapture(e.pointerId);
    hold.classList.remove('fired'); void hold.offsetWidth; hold.classList.add('holding');
    buzz = setInterval(() => haptic(4), 150);
    timer = setTimeout(async () => {
      clearInterval(buzz); hold.classList.remove('holding'); hold.classList.add('fired'); haptic([20, 60, 30]);
      const r = await request({ t: 'power', k: powerKind, delay: powerDelay });
      closeSheets();
      flash(r.ok ? T('power_sent') : T(r.error === 'denied' ? 'denied' : 'failed'), { icon: r.ok ? 'check' : 'x', error: !r.ok });
    }, 1200);
  });
  hold.addEventListener('pointerup', cancel); hold.addEventListener('pointercancel', cancel);
  hold.addEventListener('contextmenu', e => e.preventDefault());
})();
function updateScheduled() {
  const box = $('#scheduled');
  if (!box) return;
  box.hidden = !scheduledAt;
  if (scheduledAt) $('#scheduledText').textContent = T('scheduled') + ' ' + new Date(scheduledAt * 1000).toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
}
$('#cancelSchedule').addEventListener('click', async () => {
  const r = await request({ t: 'power', k: 'cancel' });
  if (r.ok) { scheduledAt = null; updateScheduled(); flash(T('schedule_cancelled')); }
});

/* ---------------------------------------------------------------- find my phone */
let audio = null, ringTimer = null;
function beep() {
  try {
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state === 'suspended') audio.resume();
    const t = audio.currentTime;
    [0, .18, .36].forEach((d, i) => {
      const o = audio.createOscillator(), g = audio.createGain();
      o.type = 'triangle'; o.frequency.value = [1318.5, 1568, 2093][i];
      g.gain.setValueAtTime(0, t + d); g.gain.linearRampToValueAtTime(.5, t + d + .02); g.gain.exponentialRampToValueAtTime(.001, t + d + .4);
      o.connect(g).connect(audio.destination); o.start(t + d); o.stop(t + d + .45);
    });
  } catch {}
}
document.addEventListener('pointerdown', () => { // browsers allow sound only after a touch
  if (!audio) try { audio = new (window.AudioContext || window.webkitAudioContext)(); } catch {}
  else if (audio.state === 'suspended') audio.resume();
}, { passive: true });
function ring(on) {
  $('#ring').hidden = !on;
  clearInterval(ringTimer);
  if (on) {
    beep(); if (navigator.vibrate) navigator.vibrate([400, 200, 400, 200, 400]);
    ringTimer = setInterval(() => { beep(); if (navigator.vibrate) navigator.vibrate([400, 200, 400]); }, 1600);
    setTimeout(() => ring(false), 60000);
  } else if (navigator.vibrate) navigator.vibrate(0);
}
$('#ringStop').addEventListener('click', () => { ring(false); send({ t: 'found' }); });

/* ---------------------------------------------------------------- shared: live text input */
function attachLiveInput(el) {
  const Z = '​​';
  let prev = Z; el.value = Z;
  el.addEventListener('input', () => {
    const v = el.value;
    let p = 0;
    while (p < prev.length && p < v.length && prev[p] === v[p]) p++;
    for (let i = 0; i < prev.length - p; i++) send({ t: 'key', k: 'backspace' });
    const added = v.slice(p).replace(/​/g, '');
    if (added) send({ t: 'text', s: added });
    prev = v;
    if (!v.startsWith(Z) || v.length > 300) { el.value = Z + v.replace(/​/g, '').slice(-100); prev = el.value; }
  });
}

/* ---------------------------------------------------------------- sliders */
function makeSlider(el, { onInput, onCommit, throttle = 90 } = {}) {
  const fill = $('b', el);
  let v = 0, last = 0, timer = null;
  const set = x => { v = Math.max(0, Math.min(1, x)); fill.style.width = (v * 100) + '%'; };
  const fromEvent = e => { const r = el.getBoundingClientRect(); return (e.clientX - r.left) / r.width; };
  const emit = () => { last = performance.now(); onInput && onInput(v); };
  el.addEventListener('pointerdown', e => {
    el.setPointerCapture(e.pointerId); el.classList.add('dragging'); set(fromEvent(e)); emit(); haptic(4);
  });
  el.addEventListener('pointermove', e => {
    if (!el.classList.contains('dragging')) return;
    set(fromEvent(e));
    clearTimeout(timer);
    if (performance.now() - last > throttle) emit(); else timer = setTimeout(emit, throttle);
  });
  const end = () => { if (!el.classList.contains('dragging')) return; el.classList.remove('dragging'); clearTimeout(timer); emit(); onCommit && onCommit(v); };
  el.addEventListener('pointerup', end); el.addEventListener('pointercancel', end);
  return { set: x => { if (!el.classList.contains('dragging')) set(x); }, get busy() { return el.classList.contains('dragging'); } };
}

/* ---------------------------------------------------------------- now playing & volume */
const fmtTime = s => { s = Math.max(0, Math.floor(s || 0)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
function setNowPlaying(m) {
  npState = m; npRecv = Date.now();
  const has = m && m.available && m.active && (m.title || m.artist);
  $('#np').hidden = !has;
  $('#playerFallback').hidden = !!has;
  if (!has) return;
  $('#npTitle').textContent = m.title || '—';
  $('#npArtist').textContent = m.artist || '';
  $('#npApp').textContent = (m.app || '').toUpperCase();
  const url = m.thumb_id ? `/api/appicon/np-${m.thumb_id}?t=${encodeURIComponent(token)}` : '';
  const art = $('#npArt');
  if (art.dataset.url !== url) {
    art.dataset.url = url;
    art.style.backgroundImage = url ? `url("${url}")` : '';
    $('#npBg').style.backgroundImage = url ? `url("${url}")` : '';
    $('svg', art).style.display = url ? 'none' : '';
  }
  playing = !!m.playing;
  $('#playBtn').classList.toggle('playing', playing);
  $('#np').classList.toggle('paused', !playing);
  tickNp();
}
function tickNp() {
  if (!npState || !npState.duration) { $('#npBar').style.width = '0'; $('#npPos').textContent = ''; $('#npDur').textContent = ''; return; }
  const pos = Math.min(npState.duration, npState.position + (npState.playing ? (Date.now() - npRecv) / 1000 : 0));
  $('#npBar').style.width = (pos / npState.duration * 100) + '%';
  $('#npPos').textContent = fmtTime(pos); $('#npDur').textContent = fmtTime(npState.duration);
}
setInterval(() => { if (currentTab === 'media' && npState && npState.playing) tickNp(); }, 500);
$('#npProgress').addEventListener('click', e => {
  if (!npState || !npState.duration) return;
  const r = e.currentTarget.getBoundingClientRect();
  const pos = (e.clientX - r.left) / r.width * npState.duration;
  send({ t: 'seek', pos }); npState.position = pos; npRecv = Date.now(); tickNp(); haptic(6);
});
const master = makeSlider($('#masterSlider'), {
  onInput: v => { send({ t: 'vol', k: 'master', v }); $('#masterVal').textContent = Math.round(v * 100); },
});
$('#masterMute').addEventListener('click', () => { send({ t: 'vol', k: 'mute', on: !$('#masterMute').classList.contains('muted'), id: 0 }); haptic(8); });
const mixSliders = new Map();
function renderVolume(m) {
  if (!m || !m.available) { $('#masterSlider').closest('.vol-row').hidden = true; return; }
  $('#masterSlider').closest('.vol-row').hidden = false;
  if (!master.busy) { master.set(m.master); $('#masterVal').textContent = Math.round(m.master * 100); }
  $('#masterMute').classList.toggle('muted', m.muted);
  $('#masterMute use').setAttribute('href', m.muted ? '#i-mute' : m.master < .4 ? '#i-voldown' : '#i-volup');
  const box = $('#mixer');
  const seen = new Set();
  for (const sess of m.sessions || []) {
    seen.add(sess.name);
    let row = box.querySelector(`[data-name="${CSS.escape(sess.name)}"]`);
    if (!row) {
      row = document.createElement('div'); row.className = 'mix-row'; row.dataset.name = sess.name;
      row.innerHTML = `<span class="mix-name"></span><div class="slider"><i></i><b></b></div><button class="vol-mute"><svg><use href="#i-volup"/></svg></button>`;
      $('.mix-name', row).textContent = sess.name;
      const sl = makeSlider($('.slider', row), { onInput: v => send({ t: 'vol', k: 'session', sid: row.dataset.sid, v }) });
      mixSliders.set(sess.name, sl);
      $('.vol-mute', row).addEventListener('click', () => { send({ t: 'vol', k: 'smute', sid: row.dataset.sid, on: !row.classList.contains('muted') }); haptic(6); });
      box.appendChild(row);
    }
    row.dataset.sid = sess.id;
    row.classList.toggle('muted', sess.muted);
    $('.vol-mute use', row).setAttribute('href', sess.muted ? '#i-mute' : '#i-volup');
    mixSliders.get(sess.name).set(sess.vol);
  }
  $$('.mix-row', box).forEach(r => { if (!seen.has(r.dataset.name)) { r.remove(); mixSliders.delete(r.dataset.name); } });
}
const bright = makeSlider($('#brightSlider'), {
  onInput: v => { send({ t: 'bright', v: Math.round(v * 100) }); $('#brightVal').textContent = Math.round(v * 100); }, throttle: 150,
});
function setBright(v) {
  $('#brightCard').hidden = v == null;
  if (v != null) { bright.set(v / 100); if (!bright.busy) $('#brightVal').textContent = v; }
}

/* ---------------------------------------------------------------- deck */
const luminance = hex => { const n = parseInt(hex.slice(1), 16); return ((n >> 16) * .299 + ((n >> 8) & 255) * .587 + (n & 255) * .114) / 255; };
const iconSvg = name => `<svg viewBox="0 0 24 24">${ICONS[name] || ICONS.bolt || ''}</svg>`;
function loadIcons() { fetch('/deck_icons.json').then(r => r.json()).then(j => { ICONS = j; renderDeck(); }).catch(() => {}); }
function keyTile(b) {
  const el = document.createElement('button');
  el.className = 'dk' + (luminance(b.color) > .7 ? ' light-c' : '');
  el.style.setProperty('--c', b.color);
  el.innerHTML = `${iconSvg(b.icon)}<span></span>`;
  $('span', el).textContent = b.label;
  return el;
}
function renderDeck() {
  const pagesBox = $('#deckPages'), grid = $('#deckGrid');
  if (!pagesBox) return;
  const pages = deck.pages || [];
  deckPage = Math.max(0, Math.min(deckPage, pages.length - 1));
  pagesBox.innerHTML = '';
  pages.forEach((p, i) => {
    const c = document.createElement('button');
    c.className = 'chip' + (i === deckPage ? ' on' : '');
    c.textContent = p.name;
    c.addEventListener('click', () => {
      if (editing && i === deckPage) return renamePage(i);
      deckPage = i; store.set('deckPage', i); renderDeck(); haptic(5);
    });
    pagesBox.appendChild(c);
  });
  if (editing) {
    const add = document.createElement('button'); add.className = 'chip add'; add.textContent = '+ ' + T('new_page');
    add.addEventListener('click', addPage); pagesBox.appendChild(add);
  }
  grid.innerHTML = '';
  grid.classList.toggle('editing', editing);
  $('#deckEdit span').textContent = T(editing ? 'done' : 'edit');
  const page = pages[deckPage];
  if (!page) return;
  page.buttons.forEach((b, i) => {
    const el = keyTile(b);
    el.style.animationDelay = (i * 22) + 'ms';
    el.addEventListener('pointerdown', e => {
      const r = el.getBoundingClientRect(), rip = document.createElement('i');
      rip.className = 'ripple'; const d = Math.max(r.width, r.height) / 2;
      rip.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX - r.left - d / 2}px;top:${e.clientY - r.top - d / 2}px`;
      el.appendChild(rip); setTimeout(() => rip.remove(), 600);
    });
    el.addEventListener('click', () => editing ? openKeyEditor(b.id) : runKey(b, el));
    grid.appendChild(el);
  });
  if (editing) {
    const add = document.createElement('button');
    add.className = 'dk add'; add.innerHTML = `<svg><use href="#i-plus"/></svg><span>${esc(T('new_key'))}</span>`;
    add.addEventListener('click', () => openKeyEditor(null));
    grid.appendChild(add);
  }
}
async function runKey(b, el) {
  haptic(12);
  const r = await request({ t: 'deck_run', bid: b.id });
  el.classList.remove('fired', 'denied'); void el.offsetWidth;
  if (r.ok) el.classList.add('fired');
  else { el.classList.add('denied'); flash(r.error === 'denied' ? T('denied') : T('failed'), { icon: 'x', error: true }); haptic(40); }
}
$('#deckEdit').addEventListener('click', () => {
  if (perms.deck === false) return flash(T('denied'), { icon: 'x', error: true });
  editing = !editing; renderDeck(); haptic(8);
});
async function saveDeck() {
  const r = await request({ t: 'deck_save', deck });
  if (r.ok && r.deck) { deck = r.deck; renderDeck(); }
  else flash(T('failed'), { icon: 'x', error: true });
}
function renamePage(i) {
  const name = prompt(T('rename_or_delete'), deck.pages[i].name);
  if (name === null) return;
  if (!name.trim()) {
    if (deck.pages.length > 1 && confirm(T('delete_page_q'))) { deck.pages.splice(i, 1); deckPage = 0; saveDeck(); }
    return;
  }
  deck.pages[i].name = name.trim().slice(0, 24); saveDeck();
}
function addPage() {
  const name = prompt(T('page_name'), T('new_page'));
  if (!name || !name.trim()) return;
  deck.pages.push({ id: Math.random().toString(16).slice(2, 10), name: name.trim().slice(0, 24), buttons: [] });
  deckPage = deck.pages.length - 1; saveDeck();
}

/* key editor sheet */
const KEY_COLORS = ['#0a84ff', '#30d158', '#ff9f0a', '#ff453a', '#bf5af2', '#ff375f', '#64d2ff', '#8e8e93', '#ffd60a', '#2c2c2e'];
const STEP_TYPES = ['keys', 'text', 'open', 'app', 'media', 'power', 'clip', 'wait'];
const MEDIA_K = ['play', 'next', 'prev', 'stop', 'volup', 'voldown', 'mute'];
const KEY_ALIAS = { '←': 'left', '→': 'right', '↑': 'up', '↓': 'down', 'esc': 'esc', 'escape': 'esc', 'enter': 'enter', 'return': 'enter',
  'del': 'delete', 'sil': 'delete', 'space': 'space', 'boşluk': 'space', 'bosluk': 'space', 'tab': 'tab', 'sol': 'left', 'sağ': 'right',
  'yukarı': 'up', 'aşağı': 'down', 'pgup': 'pageup', 'pgdn': 'pagedown', 'home': 'home', 'end': 'end', 'backspace': 'backspace', '⌫': 'backspace' };
let editKey = null;
function openKeyEditor(id) {
  if (!ICONS.bolt) loadIcons();
  const page = deck.pages[deckPage];
  const src = id ? page.buttons.find(b => b.id === id) : null;
  editKey = src ? JSON.parse(JSON.stringify(src)) : { id: Math.random().toString(16).slice(2, 10), label: T('new_key'), icon: 'bolt', color: KEY_COLORS[0], actions: [], _new: true };
  $('#keyName').value = editKey.label;
  $('#keyDelete').hidden = !src; $('#keyLeft').hidden = !src; $('#keyRight').hidden = !src;
  renderKeyEditor();
  openSheet($('#deckSheet'));
}
function renderKeyEditor() {
  const k = editKey;
  const prev = $('#keyPreview'); prev.innerHTML = ''; prev.appendChild(keyTile(k));
  const cols = $('#keyColors'); cols.innerHTML = '';
  KEY_COLORS.forEach(col => {
    const b = document.createElement('button'); b.className = 'sw' + (col === k.color ? ' on' : ''); b.style.setProperty('--c', col);
    b.addEventListener('click', () => { k.color = col; renderKeyEditor(); haptic(5); }); cols.appendChild(b);
  });
  const ig = $('#keyIcons');
  if (!ig.childElementCount || ig.dataset.sel !== k.icon) {
    ig.innerHTML = ''; ig.dataset.sel = k.icon;
    Object.keys(ICONS).forEach(n => {
      const b = document.createElement('button'); b.className = 'ig' + (n === k.icon ? ' on' : ''); b.innerHTML = iconSvg(n);
      b.addEventListener('click', () => { k.icon = n; renderKeyEditor(); haptic(5); }); ig.appendChild(b);
    });
  }
  const steps = $('#keySteps'); steps.innerHTML = '';
  if (!k.actions.length) steps.innerHTML = `<p class="empty">${esc(T('no_steps'))}</p>`;
  k.actions.forEach((a, i) => steps.appendChild(stepEditor(a, i)));
  const add = $('#addStep'); add.innerHTML = '';
  STEP_TYPES.forEach(t => {
    const c = document.createElement('button'); c.className = 'chip'; c.innerHTML = `<svg><use href="#i-plus"/></svg>${esc(T('st_' + t))}`;
    c.addEventListener('click', () => {
      const def = { keys: { keys: [] }, text: { text: '' }, clip: { text: '' }, open: { target: '' }, wait: { ms: 300 },
        media: { key: 'play' }, power: { key: 'lock' }, app: { app: '', name: '' } }[t];
      k.actions.push({ type: t, ...def });
      if (t === 'app') loadApps();
      renderKeyEditor(); haptic(6);
      setTimeout(() => steps.lastElementChild && steps.lastElementChild.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50);
    });
    add.appendChild(c);
  });
}
function stepEditor(a, i) {
  const k = editKey;
  const box = document.createElement('div'); box.className = 'step';
  box.innerHTML = `<div class="step-head"><span>${esc(T('st_' + a.type))}</span>
    <button data-m="-1"><svg><use href="#i-left"/></svg></button><button data-m="1"><svg><use href="#i-right"/></svg></button>
    <button data-m="x"><svg><use href="#i-trash"/></svg></button></div>`;
  $$('.step-head button', box).forEach(b => b.addEventListener('click', () => {
    if (b.dataset.m === 'x') k.actions.splice(i, 1);
    else { const j = i + +b.dataset.m; if (j < 0 || j >= k.actions.length) return; [k.actions[i], k.actions[j]] = [k.actions[j], k.actions[i]]; }
    renderKeyEditor(); haptic(5);
  }));
  $$('.step-head button[data-m="-1"] svg, .step-head button[data-m="1"] svg', box).forEach(s => s.style.transform = 'rotate(90deg)');
  if (a.type === 'keys') {
    const caps = document.createElement('div'); caps.className = 'keycaps';
    ['ctrl', 'alt', 'shift', 'win'].forEach(m => {
      const b = document.createElement('button'); b.textContent = m[0].toUpperCase() + m.slice(1);
      b.classList.toggle('on', a.keys.includes(m));
      b.addEventListener('click', () => {
        const mods = ['ctrl', 'alt', 'shift', 'win'].filter(x => x === m ? !a.keys.includes(m) : a.keys.includes(x));
        const main = a.keys.filter(x => !['ctrl', 'alt', 'shift', 'win'].includes(x));
        a.keys = [...mods, ...main]; b.classList.toggle('on'); haptic(4); refreshPreview();
      });
      caps.appendChild(b);
    });
    const inp = document.createElement('input'); inp.placeholder = T('key_ph');
    inp.value = a.keys.filter(x => !['ctrl', 'alt', 'shift', 'win'].includes(x)).join('').toUpperCase();
    inp.addEventListener('input', () => {
      let v = inp.value.trim().toLowerCase();
      v = KEY_ALIAS[v] || v;
      const mods = a.keys.filter(x => ['ctrl', 'alt', 'shift', 'win'].includes(x));
      a.keys = v ? [...mods, v] : mods;
    });
    caps.appendChild(inp); box.appendChild(caps);
  } else if (a.type === 'text' || a.type === 'clip') {
    const ta = document.createElement('textarea'); ta.value = a.text || '';
    ta.addEventListener('input', () => { a.text = ta.value; }); box.appendChild(ta);
  } else if (a.type === 'open') {
    const inp = document.createElement('input'); inp.value = a.target || ''; inp.placeholder = 'https://…  notepad  calc';
    inp.autocapitalize = 'off'; inp.addEventListener('input', () => { a.target = inp.value; }); box.appendChild(inp);
  } else if (a.type === 'wait') {
    const inp = document.createElement('input'); inp.type = 'number'; inp.min = 0; inp.max = 10000; inp.step = 100; inp.value = a.ms;
    inp.addEventListener('input', () => { a.ms = Math.max(0, Math.min(10000, +inp.value || 0)); }); box.appendChild(inp);
  } else if (a.type === 'command') {
    const p = document.createElement('p'); p.className = 'empty'; p.textContent = T('cmd_locked'); box.appendChild(p);
  } else {
    const sel = document.createElement('select');
    const opts = a.type === 'media' ? MEDIA_K.map(x => [x, T('m_' + x)]) : a.type === 'power' ? [['lock', T('p_lock')], ['monitor', T('p_monitor')]]
      : (apps || []).map(x => [x.id, x.name]);
    if (a.type === 'app' && !opts.length) opts.push(['', T('loading')]);
    for (const [v, t] of opts) { const o = document.createElement('option'); o.value = v; o.textContent = t; sel.appendChild(o); }
    sel.value = a.type === 'app' ? a.app : a.key;
    if (a.type === 'app' && !a.app && opts[0][0]) { a.app = opts[0][0]; a.name = opts[0][1]; }
    sel.addEventListener('change', () => {
      if (a.type === 'app') { a.app = sel.value; a.name = sel.options[sel.selectedIndex].text; } else a.key = sel.value;
    });
    box.appendChild(sel);
  }
  return box;
}
function refreshPreview() { const p = $('#keyPreview'); p.innerHTML = ''; p.appendChild(keyTile(editKey)); }
$('#keyName').addEventListener('input', e => { editKey.label = e.target.value; refreshPreview(); });
$('#deckSave').addEventListener('click', () => {
  const page = deck.pages[deckPage];
  const k = editKey; const isNew = k._new; delete k._new;
  k.actions = k.actions.filter(a => a.type !== 'keys' || a.keys.length);
  if (isNew) page.buttons.push(k);
  else page.buttons = page.buttons.map(b => b.id === k.id ? k : b);
  closeSheets(); saveDeck(); haptic([8, 40, 8]); flash(T('saved'));
});
function moveKey(d) {
  const bs = deck.pages[deckPage].buttons, i = bs.findIndex(b => b.id === editKey.id), j = i + d;
  if (i < 0 || j < 0 || j >= bs.length) return;
  [bs[i], bs[j]] = [bs[j], bs[i]]; closeSheets(); saveDeck();
}
$('#keyLeft').addEventListener('click', () => moveKey(-1));
$('#keyRight').addEventListener('click', () => moveKey(1));
$('#keyDelete').addEventListener('click', () => {
  const page = deck.pages[deckPage];
  page.buttons = page.buttons.filter(b => b.id !== editKey.id); closeSheets(); saveDeck(); haptic(20);
});

/* ---------------------------------------------------------------- apps */
let appsLoading = null;
function loadApps(force) {
  if ((apps && !force) || appsLoading) return appsLoading;
  if (perms.apps === false) { flash(T('denied'), { icon: 'x', error: true }); return null; }
  $('#appGrid').innerHTML = `<p class="empty">${esc(T('loading'))}</p>`;
  appsLoading = request({ t: 'apps' }).then(r => { appsLoading = null; if (r.items) { apps = r.items; renderApps(); } return apps; });
  return appsLoading;
}
const hue = s => { let h = 0; for (const c of s) h = (h * 31 + c.charCodeAt(0)) % 360; return h; };
function renderApps() {
  const g = $('#appGrid'); if (!apps) return;
  const q = ($('#appSearch').value || '').toLowerCase().trim();
  g.innerHTML = '';
  apps.filter(a => !q || a.name.toLowerCase().includes(q)).slice(0, 300).forEach((a, i) => {
    const b = document.createElement('button'); b.className = 'app-tile'; b.style.animationDelay = Math.min(i, 30) * 12 + 'ms';
    const ic = document.createElement('span'); ic.className = 'app-ic';
    if (a.icon) { const img = new Image(); img.loading = 'lazy'; img.src = `/api/appicon/${a.id}?t=${encodeURIComponent(token)}`; ic.appendChild(img); }
    else { ic.textContent = a.name.trim()[0].toUpperCase(); ic.style.background = `hsl(${hue(a.name)} 55% 48%)`; }
    const label = document.createElement('span'); label.textContent = a.name;
    b.append(ic, label);
    b.addEventListener('click', async () => {
      haptic(10);
      const r = await request({ t: 'launch', app: a.id });
      flash(r.ok ? `${a.name}  ${T('launched')}` : T(r.error === 'denied' ? 'denied' : 'failed'), { icon: r.ok ? 'check' : 'x', error: !r.ok });
    });
    g.appendChild(b);
  });
}
$('#appSearch').addEventListener('input', renderApps);

/* ---------------------------------------------------------------- tablet */
const tablet = $('#tablet'), tcv = $('#tabletCanvas'), tctx = tcv.getContext('2d');
function sizeTablet() {
  const m = monitors[monIndex] || { w: 16, h: 9 };
  const wrap = tablet.parentElement.getBoundingClientRect();
  let w = wrap.width, h = w * m.h / m.w;
  if (h > wrap.height && wrap.height > 100) { h = wrap.height; w = h * m.w / m.h; }
  tablet.style.width = w + 'px'; tablet.style.height = h + 'px';
  const d = devicePixelRatio || 1; tcv.width = w * d; tcv.height = h * d; tctx.setTransform(d, 0, 0, d, 0, 0);
}
(() => {
  let down = false, last = null, raf = null, pending = null;
  const at = e => { const r = tablet.getBoundingClientRect(); return { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height, px: e.clientX - r.left, py: e.clientY - r.top }; };
  const flush = () => { raf = null; if (pending) { send({ t: 'abs', x: pending.x, y: pending.y, mon: monIndex, a: 'move' }); pending = null; } };
  tablet.addEventListener('pointerdown', e => {
    tablet.setPointerCapture(e.pointerId); tablet.classList.add('used');
    const p = at(e); down = true; last = p;
    send({ t: 'abs', x: p.x, y: p.y, mon: monIndex, a: $('#tabletHover').checked ? 'move' : 'down' }); haptic(5);
  });
  tablet.addEventListener('pointermove', e => {
    if (!down) return;
    const p = at(e);
    if (!$('#tabletHover').checked) {
      const css = getComputedStyle(document.documentElement);
      tctx.strokeStyle = css.getPropertyValue('--accent').trim(); tctx.lineCap = 'round'; tctx.lineJoin = 'round';
      tctx.lineWidth = e.pressure && e.pointerType === 'pen' ? 1 + e.pressure * 5 : 3;
      tctx.beginPath(); tctx.moveTo(last.px, last.py); tctx.lineTo(p.px, p.py); tctx.stroke();
    }
    last = p; pending = p; if (!raf) raf = requestAnimationFrame(flush);
  });
  const up = e => {
    if (!down) return; down = false;
    const p = at(e); flush();
    if (!$('#tabletHover').checked) send({ t: 'abs', x: p.x, y: p.y, mon: monIndex, a: 'up' });
  };
  tablet.addEventListener('pointerup', up); tablet.addEventListener('pointercancel', up);
  $('#tabletClear').addEventListener('click', () => { tctx.clearRect(0, 0, tcv.width, tcv.height); haptic(5); });
  $('#tabletHover').addEventListener('change', e => e.target.closest('.chip').classList.toggle('on', e.target.checked));
  window.addEventListener('resize', () => { if (!$('[data-pane="tablet"]').hidden) sizeTablet(); });
})();

/* ---------------------------------------------------------------- PC folders */
let fsPath = '';
async function fsOpen(p) {
  if (perms.browse === false) return flash(T('denied'), { icon: 'x', error: true });
  fsPath = p;
  const list = $('#fsList'); list.innerHTML = `<p class="empty">${esc(T('loading'))}</p>`;
  $('#fsEmpty').hidden = true;
  let j;
  try {
    const r = await fetch(`/api/fs?p=${encodeURIComponent(p)}`, { headers: { 'X-Token': token } });
    j = await r.json();
    if (!r.ok) throw new Error(j.error);
  } catch { list.innerHTML = ''; $('#fsEmpty').hidden = false; $('#fsEmpty').textContent = T('fs_denied'); return; }
  list.innerHTML = '';
  const crumbs = $('#fsCrumbs'); crumbs.innerHTML = '';
  const home = document.createElement('button'); home.textContent = T('browse_pc'); home.onclick = () => fsOpen(''); crumbs.appendChild(home);
  if (p) {
    const parts = p.split('/');
    parts.forEach((part, i) => {
      const sep = document.createElement('i'); sep.textContent = ' / '; crumbs.appendChild(sep);
      const b = document.createElement('button'); b.textContent = i === 0 ? (j.root || part) : part;
      b.onclick = () => fsOpen(parts.slice(0, i + 1).join('/')); crumbs.appendChild(b);
    });
  }
  $('#fsBack').style.visibility = p ? 'visible' : 'hidden';
  const items = j.roots ? j.roots.map(r => ({ name: r.name, id: r.id, dir: true, root: true })) : j.items;
  if (!items.length) { $('#fsEmpty').hidden = false; $('#fsEmpty').textContent = T('fs_empty'); }
  items.slice(0, 500).forEach((it, i) => {
    const full = it.root ? it.id : `${p}/${it.name}`;
    const ft = ftype(it.name);
    const row = document.createElement(it.dir ? 'button' : 'a');
    row.className = 'fs-row'; row.style.animationDelay = Math.min(i, 20) * 15 + 'ms';
    const ic = document.createElement('span'); ic.className = 'fs-ic' + (it.dir ? ' dir' : '');
    if (it.dir) ic.innerHTML = '<svg><use href="#i-folder"/></svg>';
    else if (ft.cls === 'img') { const img = new Image(); img.loading = 'lazy'; img.src = `/api/fs/thumb?p=${encodeURIComponent(full)}&t=${encodeURIComponent(token)}`;
      img.onerror = () => { ic.innerHTML = '<svg><use href="#i-photo"/></svg>'; }; ic.appendChild(img); }
    else ic.innerHTML = `<b style="font-size:10px;font-weight:800">${esc(ft.label)}</b>`;
    const main = document.createElement('span'); main.className = 'fs-main';
    main.innerHTML = `<div class="fs-name"></div><div class="fs-sub"></div>`;
    $('.fs-name', main).textContent = it.name;
    $('.fs-sub', main).textContent = it.dir ? '' : `${bytes(it.size)}   ${new Date(it.mtime * 1000).toLocaleDateString(lang)}`;
    row.append(ic, main);
    if (it.dir) row.addEventListener('click', () => { fsOpen(full); haptic(5); });
    else { row.href = `/api/fs/get?p=${encodeURIComponent(full)}&t=${encodeURIComponent(token)}`; row.setAttribute('download', it.name); row.addEventListener('click', () => haptic(8)); }
    list.appendChild(row);
  });
}
$('#browseBtn').addEventListener('click', () => { openSheet($('#browserSheet')); fsOpen(''); });
$('#fsBack').addEventListener('click', () => { const parts = fsPath.split('/'); parts.pop(); fsOpen(parts.join('/')); });

/* ---------------------------------------------------------------- document scanner */
const scanPages = [];
async function processPage(file) {
  const bmp = await createImageBitmap(file, { imageOrientation: 'from-image' }).catch(() => null);
  const img = bmp || await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.src = URL.createObjectURL(file); });
  const scale = Math.min(1, 1700 / Math.max(img.width, img.height));
  const w = Math.round(img.width * scale), h = Math.round(img.height * scale);
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const c = cv.getContext('2d'); c.drawImage(img, 0, 0, w, h);
  if ($('#scanBw').checked) {
    const d = c.getImageData(0, 0, w, h), px = d.data, hist = new Uint32Array(256);
    for (let i = 0; i < px.length; i += 4) { const v = (px[i] * 299 + px[i + 1] * 587 + px[i + 2] * 114) / 1000 | 0; px[i] = v; hist[v]++; }
    let acc = 0, lo = 0, hi = 255; const n = w * h;
    for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc < n * .02) lo = v; if (acc < n * .90) hi = v; }
    const span = Math.max(20, hi - lo);
    for (let i = 0; i < px.length; i += 4) {
      let v = (px[i] - lo) / span; v = Math.max(0, Math.min(1, v)); v = v < .55 ? v * v * 1.2 : 1 - (1 - v) * .35; // paper white, ink dark
      const o = Math.round(Math.min(1, v) * 255); px[i] = px[i + 1] = px[i + 2] = o;
    }
    c.putImageData(d, 0, 0);
  }
  return cv;
}
function renderScan() {
  const box = $('#scanPages'); box.innerHTML = '';
  scanPages.forEach((cv, i) => {
    const d = document.createElement('div'); d.className = 'scan-page';
    const img = new Image(); img.src = cv.toDataURL('image/jpeg', .5); d.appendChild(img);
    d.insertAdjacentHTML('beforeend', `<b>${i + 1}</b><button><svg><use href="#i-x"/></svg></button>${i === scanPages.length - 1 && cv._fresh ? '<i class="scanline"></i>' : ''}`);
    cv._fresh = false;
    $('button', d).addEventListener('click', () => { scanPages.splice(i, 1); renderScan(); });
    box.appendChild(d);
  });
}
$('#scanBtn').addEventListener('click', () => { openSheet($('#scanSheet')); if (!scanPages.length) setTimeout(() => $('#scanAdd').click(), 350); });
$('#scanAdd').addEventListener('change', async e => {
  const f = e.target.files[0]; e.target.value = '';
  if (!f) return;
  const cv = await processPage(f); cv._fresh = true; scanPages.push(cv); renderScan(); haptic(10);
});
async function canvasJpeg(cv) {
  const blob = await new Promise(r => cv.toBlob(r, 'image/jpeg', .84));
  return new Uint8Array(await blob.arrayBuffer());
}
function makePdf(pages) { // pages: [{w, h, jpg: Uint8Array}] -> Blob (one image per A4 page)
  const enc = new TextEncoder(), chunks = [], offsets = [];
  let len = 0;
  const put = x => { const b = typeof x === 'string' ? enc.encode(x) : x; chunks.push(b); len += b.length; };
  const obj = (n, body) => { offsets[n] = len; put(`${n} 0 obj\n`); body(); put('\nendobj\n'); };
  put('%PDF-1.4\n%\xff\xff\n');
  const count = pages.length, kids = pages.map((_, i) => `${3 + i * 3} 0 R`).join(' ');
  obj(1, () => put('<< /Type /Catalog /Pages 2 0 R >>'));
  obj(2, () => put(`<< /Type /Pages /Kids [${kids}] /Count ${count} >>`));
  pages.forEach((p, i) => {
    const pn = 3 + i * 3, im = pn + 1, cn = pn + 2;
    const W = 595.28, H = 841.89, m = 24, s = Math.min((W - 2 * m) / p.w, (H - 2 * m) / p.h);
    const dw = p.w * s, dh = p.h * s, x = (W - dw) / 2, y = (H - dh) / 2;
    obj(pn, () => put(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /XObject << /Im${i} ${im} 0 R >> >> /Contents ${cn} 0 R >>`));
    obj(im, () => { put(`<< /Type /XObject /Subtype /Image /Width ${p.w} /Height ${p.h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${p.jpg.length} >>\nstream\n`); put(p.jpg); put('\nendstream'); });
    const content = `q ${dw.toFixed(2)} 0 0 ${dh.toFixed(2)} ${x.toFixed(2)} ${y.toFixed(2)} cm /Im${i} Do Q`;
    obj(cn, () => put(`<< /Length ${content.length} >>\nstream\n${content}\nendstream`));
  });
  const total = 3 + count * 3, xref = len;
  put(`xref\n0 ${total}\n0000000000 65535 f \n`);
  for (let n = 1; n < total; n++) put(String(offsets[n]).padStart(10, '0') + ' 00000 n \n');
  put(`trailer\n<< /Size ${total} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`);
  return new Blob(chunks, { type: 'application/pdf' });
}
$('#scanSend').addEventListener('click', async () => {
  if (!scanPages.length) return flash(T('no_pages'), { icon: 'x', error: true });
  flash(T('scan_making'), { icon: 'scan', hold: 0 });
  const pages = [];
  for (const cv of scanPages) pages.push({ w: cv.width, h: cv.height, jpg: await canvasJpeg(cv) });
  const stamp = new Date().toISOString().slice(0, 16).replace(/[T:]/g, '-');
  uploadBlob(makePdf(pages), `${lang === 'tr' ? 'Tarama' : 'Scan'} ${stamp}.pdf`);
  scanPages.length = 0; renderScan(); closeSheets();
});

/* ---------------------------------------------------------------- programs */
let procTimer = null;
async function loadProcs() {
  const r = await request({ t: 'procs' });
  if (!r.items) return;
  const list = $('#procList');
  const first = !list.childElementCount;
  list.innerHTML = '';
  r.items.forEach((p, i) => {
    const row = document.createElement('div'); row.className = 'proc-row';
    if (first) row.style.animationDelay = Math.min(i, 20) * 15 + 'ms'; else row.style.animation = 'none';
    row.innerHTML = `<div class="proc-main"><div class="proc-name"></div><div class="proc-sub"></div></div>
      <button class="proc-btn${p.watched ? ' on' : ''}" data-a="watch"><svg><use href="#i-bell"/></svg></button>
      <button class="proc-btn kill" data-a="kill"><svg><use href="#i-x"/></svg></button>`;
    $('.proc-name', row).textContent = p.name;
    $('.proc-sub', row).textContent = `${bytes(p.mem)}   ${p.cpu}% CPU` + (p.count > 1 ? `   ${T('items_n', { n: p.count })}` : '');
    $('[data-a="watch"]', row).addEventListener('click', async e => {
      const on = !e.currentTarget.classList.contains('on');
      const r2 = await request({ t: 'watch', pid: p.pid, on });
      if (r2.ok) { e.currentTarget.classList.toggle('on', on); if (on) flash(T('watching'), { icon: 'bell' }); haptic(8); }
    });
    const kill = $('[data-a="kill"]', row);
    let t = null;
    kill.addEventListener('pointerdown', e => {
      e.preventDefault(); kill.classList.add('holding'); haptic(5);
      t = setTimeout(async () => {
        kill.classList.remove('holding'); haptic([20, 40, 20]);
        const r3 = await request({ t: 'kill', pid: p.pid });
        if (r3.ok) { row.style.transition = 'opacity .3s, transform .3s'; row.style.opacity = '0'; row.style.transform = 'translateX(40px)'; setTimeout(() => row.remove(), 300); flash(`${p.name}  ${T('closed')}`); }
        else flash(T(r3.error === 'denied' ? 'denied' : 'failed'), { icon: 'x', error: true });
      }, 900);
    });
    const cancel = () => { clearTimeout(t); kill.classList.remove('holding'); };
    kill.addEventListener('pointerup', cancel); kill.addEventListener('pointerleave', cancel); kill.addEventListener('pointercancel', cancel);
    list.appendChild(row);
  });
}
$('#procsBtn').addEventListener('click', () => {
  openSheet($('#procSheet')); $('#procList').innerHTML = ''; loadProcs();
  clearInterval(procTimer); procTimer = setInterval(() => { if ($('#procSheet').classList.contains('on')) loadProcs(); else clearInterval(procTimer); }, 4000);
});

/* ---------------------------------------------------------------- notifications */
function addNotice(m) {
  const n = { key: m.key, body: m.body, ts: m.ts || Date.now() / 1000 };
  notes = [n, ...notes].slice(0, 60); store.set('bell', notes);
  flash(`${T(m.key)}: ${m.body}`, { icon: m.kind === 'download' ? 'down' : 'bell', hold: 4000 });
  haptic([15, 70, 15]);
  if (!$('#bellSheet').classList.contains('on')) $('#bellBadge').hidden = false;
  renderBell();
}
function renderBell() {
  const list = $('#bellList'); list.innerHTML = '';
  notes.forEach(n => {
    const row = document.createElement('div'); row.className = 'bell-row';
    const icon = n.key === 'download_done' ? 'down' : n.key.startsWith('battery') ? 'power' : 'bell';
    row.innerHTML = `<span class="cell-icon ${n.key === 'battery_low' ? 'red' : n.key === 'download_done' ? 'blue' : 'orange'}"><svg><use href="#i-${icon}"/></svg></span>
      <div class="bell-main"><b></b><span></span></div><span class="bell-time"></span>`;
    $('b', row).textContent = T(n.key); $('.bell-main span', row).textContent = n.body; $('.bell-time', row).textContent = ago(n.ts);
    list.appendChild(row);
  });
  list.hidden = !notes.length; $('#bellEmpty').hidden = !!notes.length;
}
$('#bellBtn').addEventListener('click', () => { renderBell(); openSheet($('#bellSheet')); $('#bellBadge').hidden = true; haptic(6); });
$('#bellClear').addEventListener('click', () => { notes = []; store.set('bell', notes); renderBell(); });

/* ---------------------------------------------------------------- link & note */
let linkUrl = null;
function showLink(url) {
  linkUrl = url; $('#linkText').textContent = url; $('#linkBanner').hidden = false;
  flash(T('link_from_pc'), { icon: 'link', hold: 3000 }); haptic([12, 60, 12]);
  if (currentTab !== 'clip') $('#clipBadge').hidden = false;
}
$('#linkOpen').addEventListener('click', () => { if (linkUrl) window.open(linkUrl, '_blank'); $('#linkBanner').hidden = true; });
$('#linkClose').addEventListener('click', () => { $('#linkBanner').hidden = true; });
const NOTE_COLORS = { yellow: ['#fff1a8', '#4a3d00'], blue: ['#cfe7ff', '#0a3a66'], green: ['#d4f5d8', '#1d4d24'],
  pink: ['#ffd6e7', '#6a1838'], purple: ['#e6dcff', '#3d2a73'], gray: ['#ececec', '#333'] };
let noteColor = 'yellow';
function renderNoteColors() {
  const box = $('#noteColors'); box.innerHTML = '';
  for (const [k, [bg]] of Object.entries(NOTE_COLORS)) {
    const b = document.createElement('button'); b.className = 'sw' + (k === noteColor ? ' on' : ''); b.style.setProperty('--c', bg);
    b.addEventListener('click', () => { noteColor = k; renderNoteColors(); haptic(5); }); box.appendChild(b);
  }
  const [bg, fg] = NOTE_COLORS[noteColor]; $('#noteText').style.background = bg; $('#noteText').style.color = fg;
}
$('#noteBtn').addEventListener('click', () => {
  $('#noteText').value = compose.value; renderNoteColors(); openSheet($('#noteSheet')); setTimeout(() => $('#noteText').focus(), 350);
});
$('#noteSend').addEventListener('click', async () => {
  const s = $('#noteText').value.trim(); if (!s) return;
  const r = await request({ t: 'note', s, color: noteColor });
  if (r.ok) { closeSheets(); compose.value = ''; flash(T('sent_note'), { icon: 'note' }); haptic([8, 40, 8]); }
  else flash(T(r.error === 'denied' ? 'denied' : 'failed'), { icon: 'x', error: true });
});

/* ---------------------------------------------------------------- commands */
const trLower = s => s.replace(/I/g, 'ı').replace(/İ/g, 'i').toLowerCase();
async function runCommand(raw) {
  const s = trLower(raw.trim()).replace(/[.!?]+$/, '');
  if (!s) return;
  let m;
  const ok = msg => { closeSheets(); flash(msg || raw, { icon: 'check' }); haptic([8, 40, 8]); };
  if ((m = s.match(/^(?:yaz|type)[:\s]+(.+)$/i))) { send({ t: 'text', s: raw.trim().replace(/^(yaz|type)[:\s]+/i, '') }); return ok(); }
  if ((m = s.match(/(?:ses(?:i)?|volume)\s*(?:seviyesi(?:ni)?)?\s*%?\s*(\d{1,3})/))) { send({ t: 'vol', k: 'master', v: Math.min(100, +m[1]) / 100 }); return ok(); }
  if ((m = s.match(/(?:parlaklı[kğ]\w*|brightness)\s*%?\s*(\d{1,3})/))) { send({ t: 'bright', v: Math.min(100, +m[1]) }); return ok(); }
  const rules = [
    [/kilitle|^lock/, () => send({ t: 'power', k: 'lock' })],
    [/ekran(ı)? kapat|display off|screen off|monitor off/, () => send({ t: 'power', k: 'monitor' })],
    [/ses(i)? (aç|yükselt|artır|arttır)|volume up|louder/, () => { for (let i = 0; i < 4; i++) send({ t: 'media', k: 'volup' }); }],
    [/ses(i)? (kıs|azalt|düşür)|volume down|quieter/, () => { for (let i = 0; i < 4; i++) send({ t: 'media', k: 'voldown' }); }],
    [/sessiz|ses(i)? kapat|^mute/, () => send({ t: 'media', k: 'mute' })],
    [/sonraki|next|^geç/, () => send({ t: 'media', k: 'next' })],
    [/önceki|previous|^geri sar/, () => send({ t: 'media', k: 'prev' })],
    [/durdur|duraklat|devam|oynat|^pause|^play|^resume/, () => send({ t: 'media', k: 'play' })],
    [/ekran görüntüsü|screenshot/, () => $('#saveShot').click()],
    [/masaüstü(nü)? göster|^masaüstü|show desktop/, () => send({ t: 'combo', k: ['win', 'd'] })],
    [/^kopyala|^copy/, () => send({ t: 'combo', k: ['ctrl', 'c'] })],
    [/^yapıştır|^paste/, () => send({ t: 'combo', k: ['ctrl', 'v'] })],
    [/^geri al|^undo/, () => send({ t: 'combo', k: ['ctrl', 'z'] })],
    [/^kaydet|^save/, () => send({ t: 'combo', k: ['ctrl', 's'] })],
  ];
  for (const [re, fn] of rules) if (re.test(s)) { fn(); return ok(); }
  if ((m = s.match(/^(?:open|start|aç)\s+(.+)$/) || s.match(/^(.+?)\s*(?:'?[yi]?\s*)?(?:aç|başlat|çalıştır)$/))) {
    const target = m[1].trim().replace(/['’]\w*$/, '');
    if (/^[\w-]+(\.[\w-]+)+(\/\S*)?$/.test(target)) { send({ t: 'open', url: 'https://' + target }); return ok(); }
    const list = await loadApps() || apps || [];
    const a = list.find(x => trLower(x.name) === target) || list.find(x => trLower(x.name).startsWith(target)) || list.find(x => trLower(x.name).includes(target));
    if (a) { send({ t: 'launch', app: a.id }); return ok(`${a.name}  ${T('launched')}`); }
  }
  for (const p of deck.pages || []) for (const b of p.buttons) if (trLower(b.label) === s) { request({ t: 'deck_run', bid: b.id }); return ok(b.label); }
  flash(T('not_understood'), { icon: 'x', error: true }); haptic(30);
}
$('#cmdBtn').addEventListener('click', () => {
  const ex = $('#cmdExamples'); ex.innerHTML = '';
  ['ex_vol', 'ex_app', 'ex_lock', 'ex_next', 'ex_site', 'ex_type'].forEach(k => {
    const c = document.createElement('button'); c.className = 'chip'; c.textContent = T(k);
    c.addEventListener('click', () => { $('#cmdInput').value = T(k); runCommand(T(k)); }); ex.appendChild(c);
  });
  openSheet($('#cmdSheet')); setTimeout(() => $('#cmdInput').focus(), 380); haptic(6);
});
$('#cmdInput').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); runCommand(e.target.value); e.target.value = ''; } });

/* ---------------------------------------------------------------- theme */
function applyTheme() {
  const t = store.get('theme', 'system');
  if (t === 'system') delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t;
  $$('[data-seg="theme"] button').forEach(b => b.classList.toggle('on', b.dataset.k === t));
  setAccent(null);
  if (currentTab === 'pc') drawChart();
}
const ACCENTS = [null, '#0a84ff', '#30d158', '#ff9f0a', '#ff375f', '#bf5af2', '#64d2ff', '#ffd60a'];
function renderSwatches() {
  const box = $('#swatches'); box.innerHTML = '';
  const own = store.get('accent', null);
  ACCENTS.forEach(col => {
    const b = document.createElement('button'); b.className = 'sw' + (col === own ? ' on' : '');
    if (col) b.style.setProperty('--c', col);
    else { b.style.setProperty('--c', pcAccent || '#888'); b.innerHTML = `<b style="font-size:10px;color:#fff">${T('pc_color')}</b>`; }
    b.addEventListener('click', () => { if (col) store.set('accent', col); else store.del('accent'); setAccent(null); renderSwatches(); haptic(5); });
    box.appendChild(b);
  });
}
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => setAccent(null));

/* ---------------------------------------------------------------- settings */
$('#settingsBtn').addEventListener('click', () => { renderSwatches(); openSheet($('#settingsSheet')); haptic(6); });
const speed = $('#speed');
function speedLabel() {
  speed.style.setProperty('--p', ((settings.speed - .5) / 2.5 * 100) + '%');
  $('#speedVal').textContent = settings.speed.toFixed(1) + '×';
}
speed.value = settings.speed; speedLabel();
speed.addEventListener('input', () => { settings.speed = +speed.value; store.set('speed', settings.speed); speedLabel(); });
$('#natural').checked = settings.natural;
$('#natural').addEventListener('change', e => { settings.natural = e.target.checked; store.set('natural', settings.natural); haptic(6); });
$('#haptics').checked = settings.haptics;
$('#haptics').addEventListener('change', e => { settings.haptics = e.target.checked; store.set('haptics', settings.haptics); haptic(6); });
$$('[data-seg="lang"] button').forEach(b => b.classList.toggle('on', b.dataset.k === lang));
$('#unpairBtn').addEventListener('click', () => {
  if (!confirm(T('unpair_confirm'))) return;
  send({ t: 'forget' });
  closeSheets(); setTimeout(unpaired, 200);
});

/* ---------------------------------------------------------------- start */
function start() {
  $('#pair').hidden = true;
  $('#app').hidden = false;
  island.style.display = '';
  initSegments();
  applyTheme();
  applyStrings();
  loadIcons();
  const wanted = new URLSearchParams(location.search).get('tab');
  showTab(order.includes(wanted) ? wanted : store.get('tab', 'files'));
  if (wanted) history.replaceState(null, '', location.pathname);
  connect();
}
applyStrings();
const hashCode = new URLSearchParams(location.hash.slice(1)).get('k');
if (token && !hashCode) start();
else if (token && hashCode) { // already paired; a fresh QR scan just opens the app
  history.replaceState(null, '', location.pathname); start();
} else showPair();
})();
