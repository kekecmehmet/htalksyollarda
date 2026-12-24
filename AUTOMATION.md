# Yayın kontrolü

Bu proje Codex masaüstü uygulamasında, bu sohbeti her gün Türkiye saatiyle 09.00'da sürdüren bir zamanlanmış görevle kontrol edilir. GitHub Actions işi değildir; bilgisayarın ve uygulamanın açık, proje klasörünün erişilebilir olması gerekir.

Tarayıcı ve YouTube oturumu gerekmez. GitHub yazma yetkisi kaybolursa yerel kayıtları koru ve kullanıcıya bildir.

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
