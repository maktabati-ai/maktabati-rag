# Shamela mit deinem KI-Assistenten benutzen

[English version](GUIDE.md)

> ## ⚠️ Du brauchst genau dieses Suchmodell (Embedding-Modell)
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Ohne dieses Modell funktioniert die Suche nach Bedeutung nicht.** Alle Bücher wurden damit in Zahlen (Vektoren) umgewandelt, und deine Frage muss mit demselben Modell umgewandelt werden. Mit einem anderen Embedding-Modell kommt keine Fehlermeldung, sondern **nur unsinnige Treffer**. Es ist ein eigener Download (2,2 GB) und nicht in diesem Datensatz enthalten. Vor jede Frage gehört `query: `.
>
> Nicht verwechseln mit dem *Sprachmodell*, das Antworten schreibt. Das ist freiwillig und frei wählbar.

Stand: 25.12.2026, erste Fassung. Getestet nur auf einem Linux-Rechner mit dem lokalen Modell Glimmer.

Die Daten liegen auf Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) und als freiwillige zweite Bibliothek [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2).

## Was es ist und was es bringt

### Stell es dir wie einen Bibliothekar vor

Du stellst eine Frage, der Bibliothekar geht an die Regale und bringt dir die passenden Seiten, jede mit Buch, Verfasser, Band und Seite. Lesen und beurteilen musst du selbst. Es ist **keine allwissende Maschine und gibt keine Fatwas**. Es ist ein Werkzeug zum Recherchieren und Nachschlagen.

### Welchen Vorteil hat das gegenüber allen Büchern als reinem Text?

| Bücher als reiner Text | Diese Bibliothek |
|---|---|
| Du findest nur genau das Wort, das du eintippst | Sie sucht nach **Bedeutung** und findet auch anders formulierte Stellen, zusammen mit der Stichwortsuche |
| Du musst den arabischen Fachbegriff kennen | Du kannst in deiner Sprache fragen, ein Sprachmodell überträgt die Frage ins Arabische |
| Du öffnest ein Buch nach dem anderen | 8.587 Bücher auf einmal, in Sekunden |
| Du musst selbst herausfinden, woher eine Stelle stammt | Jeder Treffer nennt Verfasser, Todesjahr, Band und Seite, soweit die Quelle sie angibt |
| Eingrenzen ist mühsam | Eingrenzen nach Gebiet, Rechtsschule, Epoche, Verfasser, einzelnem Buch oder eigener Büchersammlung |
| Zu groß, als dass ein KI-Assistent alles lesen könnte | Der Assistent bekommt nur die passenden Stellen und kann mit Fundstellen antworten statt aus dem Gedächtnis |

Um ein Buch von Anfang bis Ende zu lesen, ist der reine Text weiterhin besser. Dafür das Buch selbst öffnen.

### Zu Hause, ohne Cloud

Nach dem Herunterladen läuft alles **offline auf deinem eigenen Rechner**: kein Abo, keine Kosten je Frage, kein Konto, und deine Fragen bleiben bei dir. Eine Grafikkarte ist nicht nötig. Nur wenn du selbst ein Cloud-Modell anschließt (etwa Claude oder ChatGPT), gehen deine Frage und die gefundenen Stellen an dessen Anbieter.

### So suchst du gut

**Nutze beides zusammen: erst die ganze Bibliothek, dann die eingegrenzte Suche.** Die ganze Bibliothek gibt dir einen Überblick, wer zu deiner Frage geschrieben hat. Danach grenzt du ein, um einen bestimmten Gelehrten, eine Rechtsschule, eine Epoche oder ein Buch selbst zu lesen. Eine bestimmte Stelle stand in der ganzen Bibliothek bei 51 % unserer Testfragen unter den ersten zehn Treffern, im richtigen Buch bei 90 %.

1. **Gelehrten oder Buch nennen.** Beispiel: al-Ghazali über *al-Masalih al-Mursala*. Die Suche in der ganzen Bibliothek fand keine von 31 bekannten Stellen, nur in seinen Büchern waren es 18, mit der Fundstellenliste alle 31. Das ist ein einzelnes Beispiel.
2. **Das Gebiet wählen, wenn du es sicher weißt.** Mit der richtigen Rubrik standen bei arabischen Fragen 69 % statt 51 % der Stellen unter den ersten zehn, mit Rubrik und Epoche 80 %. Eine falsche Rubrik versteckt die richtige Stelle.
3. **Die Epoche wählen.** Für einen klassischen Tafsir: Rubrik Tafsir und Verfasser, die bis 600 n. H. gestorben sind. Das sind 47 Bücher, darunter at-Tabari (gest. 310).
4. **Die frühen Generationen.** Die Epoche 1–300 n. H. enthält Werke aus der Zeit der Tabiun und der Generationen danach, zum Beispiel die Tafsire von Mudschahid (gest. 104), Muqatil (gest. 150) und Sufyan ath-Thauri (gest. 161). Viele ihrer Aussagen sind nur in späteren Sammlungen wie der von at-Tabari erhalten, deshalb 301–600 mit auswählen.
5. **Frühe Werke bevorzugen.** Diese Einstellung holt ältere Verfasser nach oben, ohne spätere auszublenden. Das hilft, wenn du frühe Quellen zuerst sehen willst. Mehr richtige Treffer brachte sie in unserem Test nicht eindeutig, und früher heißt nicht richtiger.
6. **Genau fragen, immer nur eine Sache, am besten auf Arabisch**, oder ein Sprachmodell übersetzen lassen. Nenne den Begriff, den Vers oder den Fall, den du meinst. Bei Türkisch ist die Übersetzung unbedingt nötig. Hast du schon auf die Bücher eines Gelehrten eingegrenzt, lass seinen Namen in der Frage weg: Das fand in einem kleinen Test etwas mehr (19 statt 17 von 21 Fragen), das kann Zufall sein.
7. **Nichts gefunden?** Anders formulieren und noch einmal suchen. „Nicht gefunden“ heißt nie „gibt es nicht“.

### Nur im Koran suchen

*In der Online-Demo schon enthalten. Im Programm zum Herunterladen ab der Version nach 2.1.3.*

Damit findest du Verse zu einem Thema oder vergleichst Verse miteinander. Durchsucht wird nur der Korantext (6.236 Verse), keine Bücher und keine Tafsire.

- **Auf der Browserseite:** Klicke unter dem Suchfeld auf „Nur im Koran suchen“. Die anderen Filter gelten dann nicht. Mit „Bücher und Koran“ geht es zurück.
- **Mit deiner KI (MCP):** Sag es einfach, zum Beispiel: „Suche nur im Koran nach Versen über Geduld.“ Der Assistent setzt dann im Werkzeug `search_shamela` die Angabe `quran_only` auf `true`. Mit Fachgebiet, Rechtsschule, Epoche, Büchern oder Sammlung lässt sich das nicht verbinden.
- **In der Befehlszeile:** `python scripts/shamela.py search "الصبر عند المصيبة" --quran-only`

Auch hier auf Arabisch fragen. Willst du wissen, was die Gelehrten zu einem Vers sagen, suche in „Bücher und Koran“ und schreibe Sure und Nummer, zum Beispiel `Baqara 183`. Dann kommen die Tafsire. Die Suche geht nach der Bedeutung und zeigt die nächstliegenden Verse, nicht jeden Vers zu einem Thema.

## Wie es zusammenhängt

1. **Datenbank:** Texte, Vektoren und Suchindex. Daran stellst du nichts ein.
2. **Suchprogramm:** durchsucht die Datenbank. Hier liegen Rubriken, Epochen, Stichwortsuche und Übersetzung der Frage in Vektoren.
3. **Anschluss:** gibt deinem Sprachmodell acht Werkzeuge: suchen, Bücher eines Gelehrten finden, alle Fundstellen eines Fachworts auflisten, einen Vers in festen Tafsiren nachschlagen, Überlieferketten zeigen, Aussagen über einen Überlieferer zeigen, weiterlesen, Zitate prüfen.
4. **Sprachmodell:** liest die Stellen und schreibt die Antwort. Hier gehört nur der fertige Prompt hinein.

Du brauchst dein Sprachmodell nicht zu trainieren und die Datenbank nicht hineinzuladen.

## Was ein anderer Nutzer braucht

| Teil | Größe |
|---|---|
| Texte | 9,4 GB |
| Vektoren groß (2048) oder klein (1024) | 23 GB oder 12 GB |
| Suchindex | 14,6 GB |
| Stichwortindex | 6,1 GB |
| **Suchmodell `nvidia/Nemotron-3-Embed-1B-BF16` (Pflicht, eigener Download)** | **2,2 GB** |
| Ketten und Überlieferer (freiwillig) | 57 MB |
| Suchprogramm | sehr klein |

Wichtig: Die Fragen müssen mit **demselben** Suchmodell umgewandelt werden wie die Bücher. Mit einem anderen Modell passen die Zahlen nicht zusammen. Als Sprachmodell für die Antwort geht dagegen jedes, das Werkzeuge benutzen kann.

Eine Grafikkarte ist nicht nötig. Ohne sie dauerte eine Suche auf unserem Rechner (AMD Ryzen 9 9950X, 128 GB Speicher) 2 bis 6 Sekunden. Auf schwächeren Rechnern dauert es länger, das ist noch nicht getestet. Das Suchprogramm belegte etwa 14 GB Arbeitsspeicher.

Gerechnet wurde die Datenbank auf zwei AMD Radeon AI PRO R9700 (je 32 GB) in 13,5 Stunden. Das muss niemand wiederholen.

> **In deiner Sprache chatten, mit den Originalquellen.** Verbinde die Bibliothek auf deinem Rechner mit einem Sprachmodell, über MCP oder den Skill. Dann fragst du in deiner Sprache, das Modell sucht in den Büchern, liest die gefundenen Originalstellen und erklärt dir in deiner Sprache, was darin steht, mit Buch und Seite. Das ist, als würdest du einem Sprachmodell ein arabisches Buch geben und fragen, was darin zu deiner Frage steht.
>
> **Die Bibliothek selbst übersetzt nicht.** Sie ist eine Quellensuche und zeigt die Originaltexte in der Originalsprache, meist Arabisch, teils Persisch. Übersetzen und erklären kann nur das Sprachmodell, und zwar nur die gefundenen Stellen. Zum Übersetzen ganzer Bücher ist sie nicht gedacht. Ein Sprachmodell kann Fehler machen, bitte immer mit dem Original vergleichen.

## Bücher per Klick auswählen

Du brauchst nicht die ganze Bibliothek. Beim ersten Start öffnet sich eine Seite im Browser. Sie ist nur von deinem eigenen Rechner aus erreichbar, und vor dem Klick auf „Herunterladen“ wird nichts geladen. Am Anfang ist nichts ausgewählt. Geladen wird genau das, was ein Häkchen hat, und die Leiste unten zeigt immer, wie viele Bücher du gewählt hast und wie groß sie sind.

![Die Auswahlseite](choose-books.de.jpg)

1. **Wechsle oben zwischen den beiden Bibliotheken.** Deine Häkchen in der anderen Bibliothek bleiben erhalten. Viele Werke stehen in beiden.
2. **Kreuze ganze Gruppen an:** fertige Zusammenstellungen oder Fachgebiete. Noch ein Klick nimmt die Gruppe wieder heraus. Ein Strich im Kästchen heißt, dass nur ein Teil der Bücher gewählt ist.

| Zusammenstellung | Shamela: Bücher | Download | Platte | OpenITI: Werke | Download | Platte |
|---|---|---|---|---|---|---|
| Ganze Bibliothek | 8.587 | 44 GB | 62 GB | 9.507 | 31 GB | 45 GB |
| Klassisches Erbe, Verfasser bis 1300 n. H. | 4.554 | 22 GB | 29 GB | 6.661 | 14 GB | 27 GB |
| Frühe Werke, Verfasser bis 600 n. H. | 2.306 | 17 GB | 16 GB | 3.272 | 6 GB | 15 GB |
| Hadith und Tafsir aus allen Epochen | 1.779 | 9 GB | 20 GB | 2.155 | 16 GB | 16 GB |

3. **Oder suche einzelne Bücher:** Grenze die Liste nach Epoche oder Fachgebiet ein, suche auf Arabisch nach Titel oder Verfasser (in OpenITI auch in lateinischer Schrift) und hake einzelne Bücher oder die ganze Liste an. Suche und Filter ändern nur, was du siehst, nicht deine Auswahl.
4. **Bücher ohne Todesjahr** sind eine eigene Gruppe (2.428 Bücher in Shamela, 1.008 Werke in OpenITI, viele von heutigen Autoren). In den Zusammenstellungen bis 600 und bis 1300 sind sie nicht enthalten.

Die Zahlen gelten für eine Bibliothek allein und enthalten das Suchmodell, der Platz auch das Programm. Bei beiden Bibliotheken kommt das nur einmal dazu. In OpenITI hat ein Sprachmodell einige Fachgebiete vermutet (mit * markiert), 812 Werke haben keines. Die Programmpakete werden zusätzlich geladen. Der Koran ist immer dabei.

**Durchsucht werden nur die Bücher, die du auswählst, alle mit vollständigem Text.** Findest du etwas nicht, kann es in einem Buch stehen, das du weggelassen hast.

**Warum ist der Download manchmal größer als die gewählten Bücher?** In einer Datendatei stehen mehrere Bücher. Bei Shamela sind die Dateien nach Fachgebiet sortiert, bei OpenITI nach Todesjahr. Das Programm lädt jede Datei, in der mindestens eines deiner Bücher steht, behält diese Bücher und löscht den Rest sofort. Dateien ohne eines deiner Bücher werden nicht geladen.

**Anders überlegt?** Klicke auf der Suchseite auf „Andere Bücher auswählen“ oder starte `python3 start.py --choose`. Die Seite öffnet sich wieder mit deiner letzten Auswahl. Dateien, deren Bücher gleich bleiben, werden nicht noch einmal geladen. Die neue Auswahl bekommt einen eigenen Ordner; den alten löscht das Programm nicht (zum Beispiel `own-…`, `classical` oder `openiti-own-…` in `shamela-data`), das kannst du selbst tun. Ohne Browser: `python3 start.py --package classical` (oder `early`, `hadith`, `all`); mit `--openiti` bekommst du auch denselben Teil von OpenITI.

## Wenig Platz? Mit der kleinen Demo-Bibliothek anfangen

Für den Anfang brauchst du keine 62 GB:

```bash
python3 start.py --demo
```

Das nimmt den vollständigen Koran und 59 bekannte Werke, darunter fünf Tafsire (at-Tabari, al-Baghawi, ar-Razi, al-Qurtubi, Ibn Kathir). Nötig sind etwa 0,5 GB für die Bibliotheksdaten, 2,2 GB für das Suchmodell und Platz für die Python-Pakete (bis etwa 6 GB). Alles ist kostenlos, es gibt kein Abo.

**Der MCP-Server ist auch dabei.** Dein eigener Assistent kann in der Demo-Bibliothek suchen und einen Vers direkt in den fünf Tafsiren nachschlagen ([Weg 2](#weg-2-mcp-die-steckdose-für-werkzeuge)). Der MCP-Server läuft auf deinem Rechner. Einen MCP-Dienst im Internet gibt es nicht.

**Die [Online-Demo](https://huggingface.co/spaces/Maktabati/shamela-search) ist nur ein Beispiel.** Sie läuft auf einem kostenlosen Server mit wenig Rechenleistung und ohne Sprachmodell. Daten und Programm sind offen: Du kannst dir eine eigene Seite oder App darauf bauen ([Weg 5](#weg-5-eigenes-programm)), nicht kommerziell.

## Schritt 1: Mit einem Befehl einrichten und starten

**Windows:** `Maktabati-Setup.exe` aus der [neuesten Version](https://github.com/maktabati-ai/maktabati-rag/releases/latest) laden und doppelklicken. Python und alle Programmpakete sind enthalten, Administratorrechte sind nicht nötig. Windows warnt vielleicht vor einem unbekannten Programm, weil die Datei keine bezahlte Signatur hat: auf „Weitere Informationen“ und dann „Trotzdem ausführen“ klicken. Danach startest du die Suche mit dem Symbol „Maktabati“ auf dem Desktop. Dabei öffnet sich auch ein schwarzes Fenster, lass es offen, solange du suchst. Entfernen geht über die Windows-Einstellungen; deine Bücher bleiben im Ordner `shamela-data`, bis du ihn löschst.

**Linux und Mac** (und Windows ohne Installationsdatei): Du brauchst [Python](https://www.python.org/downloads/) ab Version 3.10, bis zu 62 GB freien Platz (weniger, wenn du nur einen Teil der Bücher auswählst) und Zeit für den Download.

1. `shamela-search.zip` aus der [neuesten Version](https://github.com/maktabati-ai/maktabati-rag/releases/latest) laden und entpacken.
2. Den Ordner `shamela-search` öffnen. (Wer das ganze Projekt geladen hat, findet ihn unter `skill/shamela-search`.)
3. Starten:

| System | So geht es |
|---|---|
| Windows ohne Installationsdatei | Doppelklick auf `start-windows.bat` |
| Mac | Doppelklick auf `start-mac.command` |
| Linux | `bash start-linux.sh` |

Es öffnet sich eine Seite, auf der du [deine Bücher auswählst](#bücher-per-klick-auswählen) und siehst, wie viel Platz sie brauchen. Danach installiert es alles, **auch das Suchmodell**, lädt die Bibliothek, bereitet sie vor und öffnet die Suchseite. Bricht der Download ab, einfach noch einmal starten, dann geht es weiter. Beim nächsten Mal öffnet derselbe Klick die Bibliothek ohne neuen Download.

- **Nur ausprobieren?** `python3 start.py --demo` nimmt den Koran und 59 bekannte Werke (0,5 GB Bibliotheksdaten).
- **Auch die zweite Bibliothek?** Hake sie auf der Auswahlseite an, oder nimm `python3 start.py --openiti`: Das holt ganz OpenITI mit 9.507 Werken dazu (etwa 29 GB Download, 37 GB auf der Platte). Das ist nur einmal nötig, spätere Starts finden sie von selbst.
- **Weniger Platz?** `python3 start.py --no-fast` spart 14,6 GB (mit OpenITI weitere 9,7 GB), dafür dauert die Suche in der ganzen Bibliothek länger.
- **Andere Festplatte?** Vorher die Variable `SHAMELA_DATA` auf einen Ordner dort setzen.

**Neue Version installieren (Windows):** einfach über die alte installieren, die Bücher bleiben. Vorher das schwarze Fenster schließen und KI-Programme ganz beenden, die Maktabati benutzen, zum Beispiel Claude Desktop (auch neben der Uhr).

Alles liegt in einem Ordner (`shamela-data` in deinem Benutzerordner). Zum Entfernen diesen Ordner löschen. Jeden Schritt von Hand beschreibt [setup.md](../skill/shamela-search/references/setup.md) (Englisch).

*Bisher getestet: eine ganz frische Installation mit der Demo auf einem Linux-Rechner und auf einem Mini-PC mit Windows 11 (Ryzen 7 5825U, 32 GB Arbeitsspeicher, keine Grafikkarte), dort auch eine kleine Auswahl aus beiden Bibliotheken. Noch nicht ausprobiert: Mac, Rechner mit nur 8 GB Arbeitsspeicher und die ganze Bibliothek unter Windows. Wenn etwas nicht klappt, sag uns bitte Bescheid.*

## Schritt 2: Mit deinem KI-Assistenten verbinden

**Du musst unsere Suchseite nicht benutzen, und du musst nichts zweimal herunterladen.** Das Programm aus Schritt 1 lädt die Bücher, die Seite im Browser ist zum Auswählen und Ausprobieren da. Suchen kannst du genauso mit deiner eigenen KI. Sie benutzt dieselben Bücher, die du im Programm ausgewählt hast, auch wenn du sie unter Windows mit `Maktabati-Setup.exe` geladen hast.

**Am einfachsten geht es so:**

1. Maktabati starten und das schwarze Fenster offen lassen.
2. Auf der Seite auf **„Mit meiner KI verbinden“** klicken. Dort steht der fertige Text mit den richtigen Pfaden für deinen Rechner.
3. Text kopieren, in die Einstellungen deines KI-Programms einfügen und das KI-Programm neu starten.

Die Seite im Browser kannst du danach schließen, das schwarze Fenster nicht. Wählst du später andere Bücher aus, sucht die KI in diesen.

Hier sind alle Wege im Einzelnen, such dir **einen** aus. Wo unten `/PFAD/ZU` steht, gehört der volle Pfad zu deinem Ordner hin. Mit der Windows-Installation nimm statt dessen den fertigen Text aus dem Programm.

| Du hast … | Weg |
|---|---|
| gar kein KI-Programm | **Browserseite** (Weg 1) |
| ein lokales Modell, zum Beispiel in LM Studio | **MCP** (Weg 2) |
| Claude Desktop, Claude Code, Codex oder die ChatGPT-Desktop-App | **MCP** (Weg 2) oder **Skill** (Weg 3) |
| ChatGPT oder Claude nur im Browser | **Kopieren** (Weg 4) |
| ein eigenes Programm | **Schnittstelle** (Weg 5) |

### Weg 1: Nur die Browserseite

http://127.0.0.1:8600 öffnen, fragen, lesen. Das Menü gibt es auf Deutsch, Englisch, Arabisch und Türkisch. Die Bücher bleiben arabisch, sie werden nicht übersetzt. Oben steht, welche Bücher auf deinem Rechner sind. Du kannst nach Gebiet, Rechtsschule und Epoche eingrenzen, unter „Bücherliste“ nur in bestimmten Büchern suchen oder eigene Sammlungen anlegen (siehe unten). Die Seite ist ein Beispiel: Du darfst sie verändern (`skill/shamela-search/scripts/page.html`).

Ohne Sprachmodell geht das auch, dann am besten auf Arabisch fragen. Mit einem lokalen Sprachmodell (Einstellung `LLM_URL`, siehe [setup.md](../skill/shamela-search/references/setup.md)) versteht die Seite Fragen in anderen Sprachen besser und kann eine Antwort mit Fundstellen schreiben. Rückfragen kann sie noch nicht, dafür Weg 2 oder 3 nehmen.

### Weg 2: MCP, die Steckdose für Werkzeuge

Über MCP bekommt dein Assistent acht Werkzeuge und sucht selbst. Er erhält die Originalstellen und kann sie dir in deine Sprache übersetzen und erklären.

**LM Studio (lokal, ohne Cloud):** rechts den Reiter „Program“ öffnen, `Install > Edit mcp.json` wählen und eintragen:

```json
{
  "mcpServers": {
    "shamela": {
      "command": "python3",
      "args": ["/PFAD/ZU/maktabati-rag/skill/shamela-search/scripts/mcp_server.py"]
    }
  }
}
```

Das Modell muss Werkzeuge benutzen können (tool use). Stell eine große Kontextlänge ein, denn jede Suche liefert mehrere Tausend Token Text.

**Claude Desktop:** Einstellungen > Entwickler > Konfiguration bearbeiten öffnet die richtige Datei (`claude_desktop_config.json`), ihr Ordner ist je nach Fassung verschieden. Denselben Block dort eintragen und das Programm ganz beenden und neu starten.

**Claude Code:**
```bash
claude mcp add shamela -- python3 /PFAD/ZU/maktabati-rag/skill/shamela-search/scripts/mcp_server.py
```

**Codex und ChatGPT-Desktop-App** (teilen sich laut OpenAI dieselbe Einstellung):
```bash
codex mcp add shamela -- python3 /PFAD/ZU/maktabati-rag/skill/shamela-search/scripts/mcp_server.py
```

**Hermes Agent:**
```bash
hermes mcp add shamela --command "python3" --args "/PFAD/ZU/maktabati-rag/skill/shamela-search/scripts/mcp_server.py"
```
Die Frage nach den acht Werkzeugen mit `y` bestätigen. `hermes mcp test shamela` prüft die Verbindung.

Unter Windows heißt das Programm oft `python` statt `python3`. Pfade in JSON dort mit doppeltem Schrägstrich schreiben: `C:\\Ordner\\…`.

**Die Bücher liegen auf einem anderen Rechner im Heimnetz?** Dann brauchst du auf diesem Rechner nur das Programm, nicht die Bücher. Starte die Suche auf dem anderen Rechner so, dass sie im Heimnetz erreichbar ist (`HOST`, siehe [setup.md](../skill/shamela-search/references/setup.md)), und ergänze im Block nach `args` ein Komma und `"env": {"SHAMELA_URL": "http://ADRESSE:8600"}`. Die Suche hat kein Passwort, gib sie nur in deinem eigenen Netz frei.

**Probe:** Frage „Suche in Shamela nach شروط العمل بالمصلحة المرسلة und nenne die Fundstellen“. Der Assistent muss dabei sichtbar das Werkzeug `search_shamela` benutzen. Tut er das nicht, antwortet er aus dem Gedächtnis.

### Weg 3: Skill, der Assistent liest die Anleitung selbst

Ein Skill ist ein Ordner mit einer Anleitung für den Assistenten. Er eignet sich für Assistenten, die auf deinem Rechner Befehle ausführen dürfen. Den ganzen Ordner `skill/shamela-search` hierhin kopieren:

| Programm | Ordner |
|---|---|
| Claude Code | `~/.claude/skills/shamela-search` |
| Codex | `~/.agents/skills/shamela-search` |

Danach zum Beispiel schreiben: „Richte die Shamela-Suche ein“ oder „Was sagt al-Ghazali zu …? Suche in Shamela“. Der Assistent prüft, was fehlt, und soll vor jedem Download fragen. Das ist der bequemste Weg für alle, die sich mit Befehlen nicht auskennen.

Den Skill nur im Browser hochzuladen reicht nicht: Er enthält keine Bücher, und ein Assistent im Browser erreicht deinen Rechner nicht.

### Weg 4: Kopieren, geht mit jedem Modell

Auf der Browserseite suchen, passende Stellen samt Fundstelle kopieren und zusammen mit dem Prompt aus Schritt 3 in dein Sprachmodell einfügen. So geht es auch mit ChatGPT oder Claude im Browser.

### Weg 5: Eigenes Programm

Das Programm schickt die Suche an `http://127.0.0.1:8600/api/suche` und gibt die Stellen an ein beliebiges Sprachmodell weiter, lokal oder in der Cloud:

```json
{"frage": "شروط العمل بالمصلحة المرسلة", "anzahl": 8, "epochen": ["h0001_0300", "h0301_0600"]}
```

### Lokal oder Cloud?

| | Lokales Modell | Cloud-Modell |
|---|---|---|
| Deine Frage und die gefundenen Stellen | bleiben bei dir | gehen an den Anbieter |
| Kosten | keine je Frage | meist Abo oder Preis je Nutzung |
| Internet | nicht nötig | nötig |
| Rechner | sollte kräftig sein | muss nur die Suche schaffen |

Die Datenbank selbst bleibt in beiden Fällen auf deinem Rechner. Die Adresse der Suche hat kein Passwort, stell sie deshalb nicht offen ins Internet.

**Getestet haben wir bisher** die Browserseite und den Anschluss: unter Linux mit unserem eigenen Testprogramm und einem lokalen Modell, unter Windows 11 mit einem Testskript, das genau den Text aus „Mit meiner KI verbinden“ benutzt. Dazu zwei echte KI-Programme unter Windows 11, siehe unten. LM Studio, Codex und ChatGPT sind nach den Anleitungen der Hersteller beschrieben (gelesen am 25.12.2026), aber mit unserem Anschluss **noch nicht ausprobiert**. Rückmeldungen sind willkommen.

**Was wir mit echten KI-Programmen gesehen haben (26.12.2026).** Drei Fragen: die Tafsire zu 2:183, an-Nawawi über die Absicht, welcher Berg al-Dschudi ist. Ein KI-Assistent hat die Antworten mit den gefundenen Stellen verglichen, kein Gelehrter. Es ist kein gleicher Vergleich: Claude lief einmal je Frage und noch mit den alten Regeln, Hermes zweimal mit den verbesserten. Nimm es als Hinweis und nicht als Messung.

| | Claude Desktop (Opus 5.6, Cloud, Fassung 2.1.1) | Hermes Agent mit Glimmer 1.5 30B (lokal, verbesserte Regeln) |
|---|---|---|
| Sucht von selbst in der Bibliothek | ja | ja |
| Genannte Fundstellen gibt es wirklich | alle | alle |
| Fehler beim Erklären | keine falsche Deutung gefunden, aber einzelne Meinungen ausgelassen | mehrere: falsch gedeutete Stellen, entstellte Namen, ausgelassene Meinungen |
| Zitate mit `check_quotes` geprüft | bei jeder Frage | nur bei einem Teil |

**Die Bibliothek liefert die Stellen, die Deutung kommt vom Sprachmodell.** In unserem kleinen Vergleich hatten zwei KI-Programme dieselbe Bibliothek, erklärten die Stellen aber unterschiedlich gut. Claude hat außerdem mehr und gezielter gesucht, auch mit Vorwissen, und eigenes Wissen in der Schlussfolgerung nicht immer gekennzeichnet. Welches Modell du nimmst, macht also viel aus. **Lies wichtige Stellen immer im Original nach.**

## Schritt 3: Den fertigen Prompt eintragen

Er steht in [SKILL.md](../skill/shamela-search/SKILL.md) im Abschnitt „Rules“. Den ganzen Abschnitt in das Feld „System-Prompt“ oder „Anweisungen“ kopieren. Manche Programme übernehmen ihn über MCP von selbst, darauf solltest du dich aber nicht verlassen.

Die wichtigsten Regeln darin:
- nur aus gefundenen Stellen antworten, nie aus dem Gedächtnis
- mehrteilige Fragen zerlegen und einzeln auf Arabisch suchen
- jede Aussage mit Werk, Verfasser und Fundstelle belegen
- verschiedene Meinungen nebeneinander zeigen, kein eigenes Urteil
- jedes arabische Zitat vor der Antwort am Original prüfen
- „nicht gefunden“ ehrlich sagen

## Was du damit machen kannst, mit Beispielen

| Du möchtest … | Auf der Browserseite | Frag deinen Assistenten zum Beispiel |
|---|---|---|
| Stellen zu einem Thema finden | Frage eintippen | „Was sagen die Bücher darüber, wie ein Schüler mit seinem Lehrer umgehen soll?“ |
| einen Vers verstehen | nach dem Vers oder einem Wort daraus fragen | „Was bedeutet والعصر in 103:1? Zeig die Tafsire“ |
| die **Überlieferkette (Isnad)** eines Hadith sehen | Knopf „Kette und Parallelstellen“ unter dem Hadith | „Zeig die Kette des Hadith über die Absichten in Sahih Muslim“ |
| etwas über einen **Überlieferer** lesen | Namen in der Kette antippen | „Was sagten die Kritiker über Yahya ibn Said al-Ansari?“ |
| **denselben Hadith woanders** finden | steht unter der Kette | „Wo steht dieser Hadith noch?“ |
| nur einen Gelehrten befragen | „Bücherliste“ und den Namen eintippen | „Was sagt al-Ghazali zu …? Such nur in seinen Büchern“ |
| jede Fundstelle eines Fachworts | geht dort noch nicht | „Liste alle Stellen auf, an denen الاستصلاح in al-Mustasfa steht“ |
| ein Zitat prüfen | geht dort noch nicht | „Steht dieser Satz genau so im Buch?“ |
| nur in **deiner eigenen Sammlung** suchen | die Sammlung über der Suche antippen | „Such nur in meiner Sammlung Neue Rechtsfragen“ |
| weiterlesen | Knopf „Davor und danach lesen“ | „Zeig, was davor und danach steht“ |

### Eigene Sammlungen

Du kannst Bücher unter einem eigenen Namen zusammenstellen, zum Beispiel „Neue Rechtsfragen“, und dann nur darin suchen.

1. Auf der Suchseite **„Eigene Sammlungen anlegen und bearbeiten“** antippen.
2. Einen Namen eingeben und „Anlegen“ antippen.
3. Darunter nach Titel, Verfasser oder Fachgebiet suchen und auf **+** tippen. „Alle gezeigten hinzufügen“ nimmt die ganze Liste, zum Beispiel alle Bücher eines Gelehrten.
4. Zurück auf der Suchseite die Sammlung antippen. Dann wird nur in ihren Büchern gesucht. Mehrere Sammlungen auf einmal gehen auch. Die anderen Filter gelten dann nicht.

Noch schneller: unter „Bücherliste“ Bücher antippen und „Auswahl als Sammlung speichern“ wählen. Ein Buch darf in mehreren Sammlungen stehen, auch aus beiden Bibliotheken. Nichts wird neu gerechnet, und die Bücher bleiben unverändert. Die Sammlungen liegen nur auf deinem Rechner, in `extra/my_collections.json` im Datenordner. In der kleinen Probe gibt es diese Funktion nicht.

### Mit OpenITI als zweiter Bibliothek

- Über der Suche wählst du **Beide, Shamela oder OpenITI**. Beide findet am meisten. Weißt du, wo das Buch steht, ist die einzelne Bibliothek genauer.
- Vielen OpenITI-Werken fehlt in der Quelle das Fachgebiet. Das Zeichen dahinter zeigt, woher unseres stammt: **S** = vom gleichen Buch in Shamela übernommen, **\*** = vom Sprachmodell vermutet (etwa jedes vierte falsch), **✎** = von dir gewählt. 812 Werke haben keines und fehlen, sobald du ein Gebiet wählst.
- **„Bücher selbst einordnen“** zeigt diese Werke als Liste. Fachgebiet wählen, es wird sofort gespeichert. Du kannst es zurücknehmen.
- 1.878 OpenITI-Werke haben schon in der Quelle keine Seitenzahlen. Dann nennt die Fundstelle Kapitel oder Nummer und den Hinweis بلا رقم صفحة (ohne Seitenzahl).
- Werke mit dem Hinweis auf Texterkennung enthalten viele Lesefehler.

### Überlieferketten, Schritt für Schritt

1. Den Hadith suchen, am besten auf Arabisch und mit dem Gebiet „Hadith“, zum Beispiel: `إنما الأعمال بالنيات`.
2. Ist eine Kette bekannt, steht unter der Stelle der Knopf **„Kette und Parallelstellen“**.
3. Die Kette läuft vom Gefährten bis zum Verfasser des Buches. Neben jedem Namen steht die Einstufung von Ibn Hadschar.
4. Einen Namen antippen: Dann erscheinen die Urteile der Hadithkritiker, jedes mit Buch und Seite.
5. Unter der Kette stehen andere Stellen mit demselben Hadith. Antippen zum Lesen.

**Gut zu wissen:** Den Knopf gibt es nur bei zehn Ausgaben: al-Buchari, Muslim, Abu Dawud, at-Tirmidhi (Sunan und Ilal), an-Nasai, Muwatta Malik, at-Tayalisi und zwei Ausgaben von Ibn al-Dscharud. Fehlt der Knopf, such den Hadith in einem dieser Bücher. Mit OpenITI haben auch acht seiner Hadith-Werke den Knopf. Für Ibn Madscha und Musnad Ahmad hat die Quelle keine Ketten. Die Ketten wurden automatisch zugeordnet und können Fehler enthalten. Eine Kette ist keine Einstufung des Hadith. Die Datei mit den Ketten (57 MB) kommt bei der Einrichtung mit.

## Empfohlene Einstellungen

| Einstellung | Empfehlung | Grund |
|---|---|---|
| Treffer je Suche | 8 | mehr Text verwirrt kleine Modelle eher (Erfahrungswert, nicht gemessen) |
| Gebiet | offen lassen, außer du weißt es sicher | automatische Wahl lag bei 1 von 5 Fragen falsch |
| Stichwortsuche | an | hilft bei arabischen Anfragen |
| Sprache der Suche | Arabisch | das Sprachmodell übersetzt die Frage |
| Frühe Werke bevorzugen | aus, bei Bedarf Epoche wählen | bringt keine bessere Trefferquote |
| Temperatur | 0 oder niedrig | weniger freie Erfindung |

## Was man erwarten darf

Gemessen mit je 174 Fragen, zu denen es eine bestimmte richtige Stelle gibt. Gesucht in der ganzen Bibliothek, Frage vom Sprachmodell Glimmer ins Arabische übersetzt, mit Stichwortsuche:

| Sprache der Frage | Gesuchte Stelle auf Platz 1 | unter den ersten 10 |
|---|---|---|
| Arabisch | 25 % | 53 % |
| Deutsch | 19 % | 45 % |
| Türkisch | 15 % | 40 % |
| Türkisch ohne Übersetzung | 2 % | 5 % |

- Etwa jede zweite gesuchte Stelle steht also **nicht** unter den ersten zehn. Oft steht dort eine andere Stelle zum gleichen Thema. Das zählt hier als Fehler, kann für eine Antwort aber reichen.
- „Nicht gefunden“ heißt deshalb nie „gibt es nicht“. Anders formulieren und noch einmal suchen.
- Mehr Suchanfragen auf einmal und automatisch gewählte Gebiete haben die Treffer im Test **verschlechtert**.

### Was die Prozente nicht bedeuten

Sie sagen nicht, wie oft die Antwort stimmt. Gezählt wurde nur, ob genau die eine vorher festgelegte Stelle unter 11,8 Millionen Einträgen auftaucht. Eine andere gute Stelle zählt als Fehler.

Sie sind ein Hinweis, dass die Suche in ihrer Grundfunktion zuverlässig arbeitet, kein absolutes Maß. Zuerst wurde eine Stelle ausgewählt, dann eine Frage dazu geschrieben. Beim Eingrenzen war der Filter immer richtig. Kein Gelehrter hat Fragen oder Ergebnisse geprüft.

### Eingrenzen hilft mehr als ein anderes Sprachmodell

In einem zweiten Test mit 100 neuen Fragen fanden drei Sprachmodelle (12B bis 31B) die gesuchte Stelle ähnlich oft: in der ganzen Bibliothek bei 18 bis 24 % der deutschen und türkischen und 38 bis 42 % der arabischen Fragen, im richtigen Buch bei 80 bis 91 %. Such also zuerst den richtigen Ort, bevor du das Modell wechselst. Türkisch muss immer zuerst ins Arabische übersetzt werden. Alle Zahlen und Schwächen: [METHODS.de.md](../METHODS.de.md).

### So fragst du am besten

- **Gelehrten oder Buch nennen.** Beispiel al-Ghazali und Masalih al-Mursala: Sechs Suchen in der ganzen Bibliothek fanden keine der 31 Stellen, an denen das Fachwort in drei seiner Bücher steht. Nur in seinen Büchern gesucht: 18. Mit der Fundstellenliste: alle 31. (Ein einzelnes Beispiel.)
- **Nach einem Vers oder Koranwort fragen:** Das Programm schlägt den Vers zusätzlich in fünf festen Tafsiren nach (at-Tabari, al-Baghawi, ar-Razi, al-Qurtubi, Ibn Kathir) und sucht dort auch das eigene Ergebnis des Verfassers. Die Liste steht in `scripts/tafsirs.json` und lässt sich ändern. Der Block erscheint nicht, wenn du ein Gebiet, eine Epoche oder einzelne Werke gewählt hast.
- **Nur bestimmte Bücher:** Auf der Seite unter „Bücherliste“ nach Titel oder Verfasser suchen, auch ungefähr in lateinischer Schrift (Tabari, Buchari), oder eine Rubrik durchblättern. Dann wird nur in diesen Werken gesucht.
- **Rechtsschule, Zeit oder Lage nennen**, wenn sie wichtig ist.
- Bei sehr allgemeinen Fragen fragt das Sprachmodell zurück.

## Grenzen

- Die Sammlung ist eine Auswahl von Shamela. Manche Verfasser und Richtungen fehlen. Eine Mehrheit unter den Treffern ist keine Mehrheit unter den Gelehrten.
- Ein Sprachmodell kann auch mit guten Stellen falsch folgern. In einem Test ohne Zitatprüfung standen 2 von 5 Zitaten nicht so in der Quelle. Mit Prüfung waren es in einem Test 6 von 6 richtig. Das sind einzelne Versuche, kein Beweis.
- Die Prüfung bestätigt nur den Wortlaut, nicht die Übersetzung und nicht die Deutung.
- Anmerkungen moderner Herausgeber können im Haupttext stehen.
- Das Programm gibt keine Fatwa. Jede wichtige Stelle im Original nachlesen, persönliche Fragen an einen Gelehrten.
