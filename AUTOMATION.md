# Yayın kontrolü

Bu proje Codex masaüstü uygulamasında, bu sohbeti her gün Türkiye saatiyle 09.00'da sürdüren bir zamanlanmış görevle kontrol edilir. GitHub Actions işi değildir; bilgisayarın ve uygulamanın açık, proje klasörünün erişilebilir olması gerekir. GitHub'a yazma yetkisi veya tarayıcı oturumu kaybolursa yayınlama bekler ve kullanıcıya bildirilir.

Tarayıcı bağlantısını ve YouTube oturumunu ayrı kontrol et. Tarayıcı bağlı değilse bunu erişim sorunu olarak kaydet ve bekleyen yayınları sonraki kontrolde yeniden dene. Tarayıcı dışındaki bir isteğin `LOGIN_REQUIRED` yanıtı kullanıcının oturum durumunu göstermez. Yalnızca bağlı tarayıcıdaki YouTube sayfası metne erişmek için giriş istiyorsa kullanıcıdan giriş yapmasını iste.

## Her kontrolde

1. Uzak `main` dalını kontrol et; kullanıcının yerel değişikliklerini koru. `scan-state.json` dosyasını oku. Kanalın Canlı sekmesindeki yeni yayınları ve `pending` listesini incele.
2. Yayın başlığı yüklendikten sonra Türkçe metni `content.exportYouTubeTranscript()` ile al. Hata veya eksik metin durumunda şu adımları uygula.
   - Oynatıcı “Altyazılar kullanılamıyor” dese bile açıklamayı “daha fazla” ile genişlet. “Transkripti göster” düğmesi varsa aç, zamanlı satırların yüklenmesini bekle ve dışa aktarmayı bir kez daha dene.
   - Dışa aktarma başarısız veya eksikse açık paneldeki satırları doğrudan oku. Erişilebilirlik görünümü ilk 500 satırla sınırlı kalabilir. Panelin güncel yapısını doğrulayıp tarayıcıda `tab.playwright.evaluate(() => Array.from(document.querySelectorAll('macro-markers-panel-item-view-model'), e => e.innerText))` ile zamanlı metni al. Gerekirse paneli kaydırarak devamını kontrol et.
   - Her iki yöntemde de ilk ve son zamanları yayın süresiyle karşılaştır, büyük boşlukları kontrol et. Metin eksikse veya erişilemiyorsa nedeni kaydedip yayını `pending` listesinde bırak. Yalnızca bağlam incelemesi tamamlanınca `reviewedVideoIds` listesine taşı. Tam altyazıları depoya koyma.
3. Şehir adının geçmesi yeterli değildir. Açık gezi başlangıcı, aynı şehrin caddeleri/mahalleleri üzerinde gezinme ve devam eden yer incelemesi birlikte aranır. Maç/takım sohbeti, gelecek planı, başka yayındaki gezinin anılması ziyaret değildir. Belirsiz eşleştirmeyi otomatik ekleme; kanıt notuyla incelemeye bırak.
4. Doğrulanan yeni şehir için `visits.json` kaydını, yerel şeffaf kulüp logosunu, kulüp zemin rengini, kaynakları ve `visit-evidence.md` dosyasını güncelle. Plaka iki basamaklıdır. Kullanıcı onaylı Burdur kaydının altyazı doğrulamasını tamamla. Video URL'sinde zaman damgası veya takip parametresi bulunmasın.
5. `visitOrder` yayınların gerçek kronolojisini izler; gecikmeli bulunan eski gezi en yeni yapılmaz. Mevcut şehir yeniden gezilirse yeni yayını kanıt notuna ekle, tek şehir kaydını en son doğrulanan geziye bağla ve sıralamayı güncelle. Aynı video/şehir çiftini tekrar işleme.
6. JSON, 01–81 plakalar, benzersiz kayıtlar, URL ve logo dosyalarını doğrula. Yerel haritada yeni şehirlerin görünmesini kontrol et. Yalnızca göreve ait dosyaları commit et ve `kekecmehmet/htalksyollarda` deposuna gönder. GitHub Pages'teki `visits.json` ve logoları doğrulamadan canlıya geçti deme.
7. İncelenen video kimliklerini ve bekleyen işleri `scan-state.json` dosyasına kaydet. Bağlantı, altyazı veya oturum hatasını boş sonuç sanma. Doğrulanamayan şehirler için tahminî kayıt oluşturma.

Bu görev yeni şehir ekleme ve ilgili site değişikliklerini yayımlama yetkisiyle kurulmuştur; rutin güncellemelerde tekrar izin istemez. Oturum açma gerekiyorsa kullanıcıdan yalnızca bu engeli gidermesini ister.
