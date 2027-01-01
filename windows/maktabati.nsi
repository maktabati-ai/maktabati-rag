; Installer for Windows, built on Linux with build.sh (NSIS 3)
Unicode true
SetCompressor /SOLID /FINAL lzma
SetCompressorDictSize 64
!include MUI2.nsh
!include LogicLib.nsh
!include x64.nsh
Name "Maktabati"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\Maktabati"
InstallDirRegKey HKCU "Software\Maktabati" "Folder"
RequestExecutionLevel user
ManifestDPIAware true
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "Maktabati"
VIAddVersionKey "FileDescription" "Maktabati Setup"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "LegalCopyright" "maktabati.ai"
!define UNINST "Software\Microsoft\Windows\CurrentVersion\Uninstall\Maktabati"
!define MUI_ICON "maktabati.ico"
!define MUI_UNICON "maktabati.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "side.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "side.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP "head.bmp"
!define MUI_HEADERIMAGE_UNBITMAP "head.bmp"
!define MUI_INSTFILESPAGE_COLORS "7FE0B0 0B1A1F"
!define MUI_INSTFILESPAGE_PROGRESSBAR "smooth"
!define MUI_FINISHPAGE_LINK "maktabati.ai"
!define MUI_FINISHPAGE_LINK_LOCATION "https://maktabati.ai"
BrandingText "Maktabati ${VERSION}"
ShowInstDetails nevershow
ShowUninstDetails nevershow
!define MUI_WELCOMEPAGE_TEXT "$(welcome)"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\maktabati.cmd"
!define MUI_FINISHPAGE_RUN_TEXT "$(open)"
!define MUI_FINISHPAGE_TEXT "$(finish)"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "German"
!insertmacro MUI_LANGUAGE "Turkish"
!insertmacro MUI_LANGUAGE "Arabic"
LangString welcome ${LANG_ENGLISH} "This installs the search program (about 1 GB). No administrator rights are needed.$\r$\n$\r$\nAfterwards a page opens in your browser. There you choose the books you want. Only then are the books and the embedding model (2.2 GB) downloaded.$\r$\n$\r$\nPlease note: Maktabati only searches and does not translate. Ask your question in Arabic, or connect your own AI: it translates for you."
LangString welcome ${LANG_GERMAN} "Hiermit wird das Suchprogramm installiert (etwa 1 GB). Administratorrechte sind nicht nötig.$\r$\n$\r$\nDanach öffnet sich eine Seite im Browser. Dort wählst du deine Bücher aus. Erst dann werden die Bücher und das Suchmodell (2,2 GB) geladen.$\r$\n$\r$\nWichtig: Maktabati sucht nur und übersetzt nicht. Stell deine Frage auf Arabisch oder verbinde deine eigene KI: Sie übersetzt für dich."
LangString welcome ${LANG_TURKISH} "Arama programı kurulacak (yaklaşık 1 GB). Yönetici hakları gerekmez.$\r$\n$\r$\nArdından tarayıcıda bir sayfa açılır. Orada istediğin kitapları seçersin. Kitaplar ve arama modeli (2,2 GB) ancak ondan sonra indirilir.$\r$\n$\r$\nÖnemli: Maktabati yalnızca arar, çeviri yapmaz. Sorunu Arapça yaz ya da kendi yapay zekânı bağla: Senin için çevirir."
LangString welcome ${LANG_ARABIC} "سيُثبَّت برنامج البحث (نحو 1 GB)، ولا حاجة إلى صلاحيات المسؤول.$\r$\n$\r$\nثم تُفتح صفحة في المتصفح تختار فيها كتبك. وبعد ذلك فقط تُنزَّل الكتب ونموذج البحث (2.2 GB).$\r$\n$\r$\nتنبيه: Maktabati للبحث فقط ولا يترجم. اكتب سؤالك بالعربية، أو صِل برنامج الذكاء الاصطناعي لديك فيترجم لك."
LangString open ${LANG_ENGLISH} "Open Maktabati now and choose books"
LangString open ${LANG_GERMAN} "Maktabati jetzt öffnen und Bücher auswählen"
LangString open ${LANG_TURKISH} "Maktabati’yi şimdi aç ve kitap seç"
LangString open ${LANG_ARABIC} "افتح Maktabati الآن واختر الكتب"
LangString finish ${LANG_ENGLISH} "From now on, start the search with the Maktabati icon on your desktop. A black window opens as well. Keep it open while you search."
LangString finish ${LANG_GERMAN} "Ab jetzt startest du die Suche mit dem Symbol „Maktabati“ auf dem Desktop. Dabei öffnet sich auch ein schwarzes Fenster. Lass es offen, solange du suchst."
LangString finish ${LANG_TURKISH} "Bundan sonra aramayı masaüstündeki Maktabati simgesiyle başlatırsın. Ayrıca siyah bir pencere açılır. Arama yaptığın sürece onu açık bırak."
LangString finish ${LANG_ARABIC} "من الآن تبدأ البحث بأيقونة Maktabati على سطح المكتب. وتُفتح معها نافذة سوداء، فاتركها مفتوحة ما دمت تبحث."
LangString choose ${LANG_ENGLISH} "Maktabati - choose books"
LangString choose ${LANG_GERMAN} "Maktabati - Bücher auswählen"
LangString choose ${LANG_TURKISH} "Maktabati - kitap seç"
LangString choose ${LANG_ARABIC} "Maktabati - اختيار الكتب"
LangString running ${LANG_ENGLISH} "Maktabati is still in use. Close the black window. If an AI program uses Maktabati (for example Claude Desktop or Hermes), quit it completely, also next to the clock.$\r$\n$\r$\nThen try again."
LangString running ${LANG_GERMAN} "Maktabati wird noch benutzt. Schließe das schwarze Fenster. Benutzt ein KI-Programm Maktabati (zum Beispiel Claude Desktop oder Hermes), beende es ganz, auch neben der Uhr.$\r$\n$\r$\nVersuche es dann erneut."
LangString running ${LANG_TURKISH} "Maktabati hâlâ kullanılıyor. Siyah pencereyi kapat. Bir yapay zekâ programı Maktabati’yi kullanıyorsa (örneğin Claude Desktop veya Hermes), onu saatin yanındaki simgeden de tamamen kapat.$\r$\n$\r$\nSonra yeniden dene."
LangString running ${LANG_ARABIC} "ما زال Maktabati قيد الاستعمال. أغلق النافذة السوداء. وإن كان برنامج ذكاء اصطناعي يستعمله (مثل Claude Desktop أو Hermes) فأغلقه تمامًا، ومن جوار الساعة أيضًا.$\r$\n$\r$\nثم حاول من جديد."
LangString data ${LANG_ENGLISH} "The program is removed. Your books and the embedding model are kept. They are in the folder “shamela-data” in your user folder. Delete it yourself if you no longer need them."
LangString data ${LANG_GERMAN} "Das Programm ist entfernt. Deine Bücher und das Suchmodell bleiben erhalten. Sie liegen im Ordner „shamela-data“ in deinem Benutzerordner. Lösche ihn selbst, wenn du sie nicht mehr brauchst."
LangString data ${LANG_TURKISH} "Program kaldırıldı. Kitapların ve arama modeli duruyor. Kullanıcı klasöründeki “shamela-data” klasöründedir. Artık gerekmiyorsa kendin silebilirsin."
LangString data ${LANG_ARABIC} "أُزيل البرنامج، وبقيت كتبك ونموذج البحث في المجلد «shamela-data» في مجلد المستخدم. احذفه بنفسك إن لم تعد تحتاج إليه."
LangString bit64 ${LANG_ENGLISH} "Maktabati needs 64-bit Windows."
LangString bit64 ${LANG_GERMAN} "Maktabati braucht ein 64-Bit-Windows."
LangString bit64 ${LANG_TURKISH} "Maktabati için 64 bit Windows gerekir."
LangString bit64 ${LANG_ARABIC} "يحتاج Maktabati إلى ويندوز 64 بت."
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "$(bit64)" /SD IDOK
    Abort
  ${EndIf}
FunctionEnd
; a program that is running keeps python.exe open for writing by others
!macro CheckRunning
  ${If} ${FileExists} "$INSTDIR\python\python.exe"
    ClearErrors
    FileOpen $0 "$INSTDIR\python\python.exe" a
    ${If} ${Errors}
      MessageBox MB_ICONEXCLAMATION "$(running)" /SD IDOK
      SetErrorLevel 3
      Quit
    ${EndIf}
    FileClose $0
  ${EndIf}
!macroend
Section
  !insertmacro CheckRunning
  ; only the program's own two folders are replaced
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  SetOutPath "$INSTDIR"
  File /r "${BUILD}/python"
  File /r "${BUILD}/app"
  File maktabati.cmd
  File maktabati.ico
  File ..\LICENSE
  CreateShortcut "$DESKTOP\Maktabati.lnk" "$INSTDIR\maktabati.cmd" "" "$INSTDIR\maktabati.ico"
  RMDir /r "$SMPROGRAMS\Maktabati"
  CreateDirectory "$SMPROGRAMS\Maktabati"
  CreateShortcut "$SMPROGRAMS\Maktabati\Maktabati.lnk" "$INSTDIR\maktabati.cmd" "" "$INSTDIR\maktabati.ico"
  CreateShortcut "$SMPROGRAMS\Maktabati\$(choose).lnk" "$INSTDIR\maktabati.cmd" "--choose" "$INSTDIR\maktabati.ico"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKCU "Software\Maktabati" "Folder" "$INSTDIR"
  WriteRegStr HKCU "${UNINST}" "DisplayName" "Maktabati"
  WriteRegStr HKCU "${UNINST}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNINST}" "Publisher" "maktabati.ai"
  WriteRegStr HKCU "${UNINST}" "URLInfoAbout" "https://maktabati.ai"
  WriteRegStr HKCU "${UNINST}" "DisplayIcon" "$INSTDIR\maktabati.ico"
  WriteRegStr HKCU "${UNINST}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr HKCU "${UNINST}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
  WriteRegDWORD HKCU "${UNINST}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINST}" "NoRepair" 1
  WriteRegDWORD HKCU "${UNINST}" "EstimatedSize" ${KB}
SectionEnd
Section Uninstall
  !insertmacro CheckRunning
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  Delete "$INSTDIR\maktabati.cmd"
  Delete "$INSTDIR\maktabati.ico"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Maktabati.lnk"
  RMDir /r "$SMPROGRAMS\Maktabati"
  DeleteRegKey HKCU "${UNINST}"
  DeleteRegKey HKCU "Software\Maktabati"
  MessageBox MB_ICONINFORMATION "$(data)" /SD IDOK
SectionEnd
