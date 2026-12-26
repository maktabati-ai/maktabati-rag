"""The messages in the black window: English, German or Turkish, like the computer. MAKTABATI_LANG=en changes it. Arabic is left out because many of these windows show it in the wrong order."""
import os,sys
def _lang():
    l=os.environ.get('MAKTABATI_LANG','')
    if not l and os.name=='nt':
        try: import ctypes; l={7:'de',31:'tr'}.get(ctypes.windll.kernel32.GetUserDefaultUILanguage()&0x3ff,'en')
        except Exception: pass
    return (l or os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG') or 'en')[:2].lower()
LANG=_lang(); I={'de':0,'tr':1}.get(LANG)
W={
'Folder':('Ordner','Klasör'),
'Space needed: about {n} GB (free: {f} GB)':('Platzbedarf: etwa {n} GB (frei: {f} GB)','Gereken yer: yaklaşık {n} GB (boş: {f} GB)'),
'Downloads':('Geladen wird','İndirilecekler'),
'program packages':('Programmpakete','program paketleri'),
'the embedding model {m} (required)':('das Suchmodell {m} (nötig)','arama modeli {m} (gerekli)'),
'the demo library':('die Demo-Bibliothek','demo kütüphanesi'),
'only the Quran':('nur der Koran','yalnızca Kur’an'),
'{n} books':('Bücher: {n}','{n} kitap'),
'Not enough free space. Choose another folder with SHAMELA_DATA, or fewer books with --choose.':('Zu wenig freier Platz. Nimm weniger Bücher (Start mit --choose) oder einen anderen Ordner (Variable SHAMELA_DATA).','Yeterli boş yer yok. Daha az kitap seçin (--choose) veya SHAMELA_DATA ile başka bir klasör belirtin.'),
'Download and install now? [y/N] ':('Jetzt herunterladen und installieren? [j/N] ','Şimdi indirilip kurulsun mu? [e/H] '),
'Nothing was changed.':('Es wurde nichts geändert.','Hiçbir şey değiştirilmedi.'),
'Installing program packages. This takes about 5 to 10 minutes ...':('Programmpakete werden installiert. Das dauert etwa 5 bis 10 Minuten ...','Program paketleri kuruluyor. Yaklaşık 5-10 dakika sürer ...'),
'Downloading what is still missing. Large libraries can take hours. If it stops, just start again, it continues.':('Was noch fehlt, wird heruntergeladen. Große Bibliotheken können Stunden dauern. Bricht es ab, starte einfach neu, dann geht es weiter.','Eksik olanlar indiriliyor. Büyük kütüphaneler saatler sürebilir. Durursa yeniden başlatın, kaldığı yerden devam eder.'),
'Preparing the search files ...':('Die Suche wird vorbereitet ...','Arama dosyaları hazırlanıyor ...'),
'Preparation failed. The message above says why.':('Die Vorbereitung ist fehlgeschlagen. Der Grund steht in der Meldung darüber.','Hazırlık başarısız oldu. Nedeni yukarıdaki iletide yazıyor.'),
'Starting the search program. The first start can take one or two minutes ...':('Das Suchprogramm startet. Beim ersten Mal kann es ein bis zwei Minuten dauern ...','Arama programı başlatılıyor. İlk açılış bir iki dakika sürebilir ...'),
'The library is open:':('Die Bibliothek ist offen:','Kütüphane açık:'),
'Keep this window open. Stop with Ctrl+C.':('Lass dieses Fenster offen. Beenden mit Strg+C.','Bu pencereyi açık bırakın. Kapatmak için Ctrl+C.'),
'You can also search with your own AI: click “Connect my AI” on the page.':('Du kannst auch mit deiner eigenen KI suchen: Klick auf der Seite auf „Mit meiner KI verbinden“.','Kendi yapay zekânızla da arayabilirsiniz: sayfada “Yapay zekâma bağla” düğmesine tıklayın.'),
'Already running:':('Läuft bereits:','Zaten çalışıyor:'),
'The search program is still running with the earlier books ({u}). Stop it there with Ctrl+C, then start again. Your choice is saved.':('Das Suchprogramm läuft noch mit den bisherigen Büchern ({u}). Beende es dort mit Strg+C und starte dann neu. Deine Auswahl ist gespeichert.','Arama programı hâlâ önceki kitaplarla çalışıyor ({u}). Orada Ctrl+C ile kapatıp yeniden başlatın. Seçiminiz kaydedildi.'),
'Stopped.':('Beendet.','Kapatıldı.'),
'Not in use at the moment. You can delete these folders if you no longer need them:':('Zurzeit nicht benutzt. Diese Ordner kannst du löschen, wenn du sie nicht mehr brauchst:','Şu anda kullanılmıyor. Artık gerekmiyorsa bu klasörleri silebilirsiniz:'),
'Choose your books in the browser. If no page opens, open this address yourself:':('Wähle deine Bücher im Browser aus. Falls sich keine Seite öffnet, öffne diese Adresse selbst:','Kitaplarınızı tarayıcıda seçin. Sayfa açılmazsa bu adresi kendiniz açın:'),
'Nothing is downloaded before you press the button there. Stop with Ctrl+C.':('Geladen wird erst, wenn du dort auf den Knopf drückst. Beenden mit Strg+C.','Oradaki düğmeye basmadan hiçbir şey indirilmez. Kapatmak için Ctrl+C.'),
'{a} of {n} files':('{a} von {n} Dateien','{n} dosyadan {a} tanesi'),
'{n} entries are ready.':('{n} Textstellen sind bereit.','{n} metin hazır.'),
'finished: {x}':('fertig: {x}','hazır: {x}'),
'finding the tafsir of every verse ...':('Zu jedem Vers werden die Tafsir-Stellen gesucht ...','Her ayetin tefsiri aranıyor ...'),
'keyword index: {a} of {n}':('Wortsuche: {a} von {n}','kelime dizini: {a} / {n}'),
}
def num(n,k=0): x=f'{n:,.{k}f}'; return x if I is None else x.translate({44:'.',46:','})
def say(x,/,**k): return (W[x][I] if I is not None and x in W else x).format(**k)
