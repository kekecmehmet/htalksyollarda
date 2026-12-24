# Yayın kontrolü

GitHub Actions her gün 06.00 UTC (Türkiye saatiyle 09.00) civarında çalışır. Bilgisayar ve Codex kapalı olabilir. Elle deneme için Actions → HTalks yayın kontrolü → Run workflow.

GitHub sunucularından doğrudan altyazı istekleri engellenebilir. [Supadata](https://dash.supadata.ai/) anahtarını [Actions secret](https://github.com/kekecmehmet/htalksyollarda/settings/secrets/actions/new) olarak SUPADATA_API_KEY adıyla kaydet. Anahtarı dosyaya yazma. Yalnızca mevcut Türkçe altyazı istenir. Servis kotası geçerlidir. İlgili metin bölümleri GitHub Models'a gönderilir. Tam metin kaydedilmez. Yeni armalar için clubs.json içindeki FutbolLogo seçimleri kullanılır. Eşleşme veya kanıt yetersizse yayın bekler.

Masaüstü görevi önce git fetch origin main ile uzak durumu kontrol etsin. Çalışma ağacı temizse git merge --ff-only origin/main ile güncellesin. Yerel çalışmayı asla ezme. Uzak scan-state.json içinde cloudReady true ve son zamanlanmış GitHub kontrolü başarılıysa sessizce çık. Aksi halde aşağıdaki yedek kontrolü uygula. Bekleyenlerin gerçek sırasını streamOrder içinde koru.

## Yerel kurulum

Proje kökünde Python 3.12 ile aşağıdaki komutları yalnızca ortam veya bağımlılıklar eksikse çalıştır. Ortam depo dışında kalır.

```sh
python3 -m venv ../.htalks-env
../.htalks-env/bin/python -m pip install -r requirements-scan.txt
```

## Her kontrolde

1. Uzak `main` dalını kontrol et; kullanıcının yerel değişikliklerini koru. `scan-state.json` dosyasını oku. Kanalın Canlı sekmesindeki yeni yayınları ve `pending` listesini incele.
2. Yeni ve bekleyen her tamamlanmış yayın için proje kökünde `timeout 180 ../.htalks-env/bin/python scan_transcript.py VIDEO_ID` çalıştır. VIDEO_ID yerine 11 karakterlik YouTube kimliğini yaz. Canlı veya planlanan yayını bitene kadar beklet.
   - Araç önce youtube-transcript-api, sonra gerekirse yt-dlp ile yalnızca Türkçe metni alır. Standart çıktı geçici dosya yoludur. Tanı bilgileri ayrı yazılır. Zaman aşımında bir kez `--fallback-first` ile dene.
   - Çıkış 0 ise ilk ve son zamanı, aralıkları ve konuşmanın bağlamını incele. 60 saniyelik boşluk kontrolü tek başına bütünlük kanıtı değildir. Çıkış 2 ve dosya yolu varsa süre doğrulanamamıştır. Kayıt süresini bağımsız olarak saniye cinsinden doğrulayabilirsen `--duration SANIYE` ile yeniden çalıştır. Diğer hatalarda veya eksik metinde yayını nedeni ile `pending` listesinde tut. Tarayıcı zaten bağlıysa yalnızca ek bir kaynak olarak kullanılabilir.
   - Bağlı tarayıcı bulunmasını bekleme. Kullanıcıdan YouTube açmasını, giriş yapmasını veya kontrolü tekrar başlatmasını isteme. Bekleyen kayıtları her kontrolde kendin yeniden dene. Kalıcı bir hata varsa nedeni bildir. Yalnızca bağlam incelemesi tamamlanan kayıtları `reviewedVideoIds` listesine taşı. Geçici metni inceleme sonunda sil, depoya koyma.
3. Şehir adının geçmesi yeterli değildir. Açık gezi başlangıcı, aynı şehrin caddeleri/mahalleleri üzerinde gezinme ve devam eden yer incelemesi birlikte aranır. Maç/takım sohbeti, gelecek planı, başka yayındaki gezinin anılması ziyaret değildir. Belirsiz eşleştirmeyi otomatik ekleme; kanıt notuyla incelemeye bırak.
4. Doğrulanan yeni şehir için `visits.json` kaydını, yerel şeffaf kulüp logosunu, kulüp zemin rengini, kaynakları ve `visit-evidence.md` dosyasını güncelle. Plaka iki basamaklıdır. Video URL'sinde zaman damgası veya takip parametresi bulunmasın.
5. `visitOrder` yayınların gerçek kronolojisini izler; gecikmeli bulunan eski gezi en yeni yapılmaz. Mevcut şehir yeniden gezilirse yeni yayını kanıt notuna ekle, tek şehir kaydını en son doğrulanan geziye bağla ve sıralamayı güncelle. Aynı video/şehir çiftini tekrar işleme.
6. JSON, 01–81 plakalar, benzersiz kayıtlar, URL ve logo dosyalarını doğrula. Yerel haritada yeni şehirlerin görünmesini kontrol et. Yalnızca göreve ait dosyaları commit et ve `kekecmehmet/htalksyollarda` deposuna gönder. GitHub Pages'teki `visits.json` ve logoları doğrulamadan canlıya geçti deme.
7. İncelenen video kimliklerini ve bekleyen işleri `scan-state.json` dosyasına kaydet. Bağlantı, altyazı veya oturum hatasını boş sonuç sanma. Doğrulanamayan şehirler için tahminî kayıt oluşturma.

Bu görev yeni şehir ekleme ve ilgili site değişikliklerini yayımlama yetkisiyle kurulmuştur; rutin güncellemelerde tekrar izin istemez.
