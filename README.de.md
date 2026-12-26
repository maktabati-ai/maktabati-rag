# maktabati-rag

Wie die Vektordatenbanken von [maktabati.ai](https://maktabati.ai) gebaut werden (Version 2, Dezember 2026).

[English version](README.md)

**Ziel:** Eine offene, nicht kommerzielle Bibliothek islamischer Texte, die jeder offline auf dem eigenen Rechner durchsuchen kann. صدقة جارية

**Stand 26.12.2026:** Beide Bibliotheken sind fertig und geprüft: Shamela (8.587 Bücher, 11.773.526 Einträge, gerechnet in 13,5 Stunden auf zwei AMD R9700) und OpenITI (9.507 Werke, 7.852.978 Einträge, 9 Stunden 14 Minuten). Das Suchprogramm kann beide zusammen durchsuchen. Suchprogramm und KI-Skill gibt es in einer ersten Fassung, getestet auf einem Linux-Rechner und, mit der Demo und kleinen Auswahlen, auf einem Mini-PC mit Windows 11. Wie alles getestet wurde, mit Grenzen und Fehlern: **[METHODS.de.md](METHODS.de.md)**.

> **In deiner Sprache chatten, mit den Originalquellen.** Verbinde die Bibliothek auf deinem Rechner mit einem Sprachmodell, über MCP oder den Skill. Dann fragst du in deiner Sprache, das Modell sucht in den Büchern, liest die gefundenen Originalstellen und erklärt dir in deiner Sprache, was darin steht, mit Buch und Seite. Das ist, als würdest du einem Sprachmodell ein arabisches Buch geben und fragen, was darin zu deiner Frage steht.
>
> **Die Bibliothek selbst übersetzt nicht.** Sie ist eine Quellensuche und zeigt die Originaltexte in der Originalsprache, meist Arabisch, teils Persisch. Übersetzen und erklären kann nur das Sprachmodell, und zwar nur die gefundenen Stellen. Zum Übersetzen ganzer Bücher ist sie nicht gedacht. Ein Sprachmodell kann Fehler machen, bitte immer mit dem Original vergleichen.

> ## ⚠️ Du brauchst genau dieses Suchmodell (Embedding-Modell)
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Ohne dieses Modell funktioniert die Suche nach Bedeutung nicht.** Alle Bücher wurden damit in Zahlen (Vektoren) umgewandelt, und deine Frage muss mit demselben Modell umgewandelt werden. Mit einem anderen Embedding-Modell kommt keine Fehlermeldung, sondern **nur unsinnige Treffer**. Es ist ein eigener Download (2,2 GB) und nicht in diesem Datensatz enthalten. Vor jede Frage gehört `query: `.
>
> Nicht verwechseln mit dem *Sprachmodell*, das Antworten schreibt. Das ist freiwillig und frei wählbar.

## Suchqualität kurz erklärt: bitte vor dem Urteil lesen

**Die Datenbank herunterzuladen ist nur der erste Schritt.** Wie gut die Treffer sind, hängt auch davon ab, wie du suchst und welches Sprachmodell du benutzt.

**So sind die Zahlen zu lesen.** Sie sind ein Hinweis, dass die Suche in ihrer Grundfunktion zuverlässig arbeitet. Sie sind **kein** absolutes Maß für die Qualität. In den strengen Tests wurde zuerst eine Stelle ausgewählt und dann eine Frage dazu geschrieben. Nur diese Stelle zählt, auch wenn eine andere die Frage besser beantwortet. Die echte Qualität können nur Menschen beurteilen, die eigene Fragen stellen und die Quellen kennen.

**1. Eine ganz bestimmte Stelle finden (strenger Test).** Anteil der Fragen, bei denen die gesuchte Stelle unter den ersten zehn Treffern stand (Recall@10). 348 Fragen an Shamela, 360 an arabische Werke in OpenITI, auf Arabisch gestellt, Suche nach Bedeutung und Stichwort:

| Wo gesucht wird | Shamela | OpenITI |
|---|---|---|
| ganze Bibliothek | 51 % | 51 % |
| richtige Epoche | 66 % | 66 % |
| richtiges Fachgebiet | 69 % | 67 % |
| richtiges Fachgebiet und richtige Epoche | 80 % | 76 % |
| Bücher des richtigen Verfassers | 89 % | 87 % |
| das richtige Buch | 90 % | 89 % |

**2. Eine Recherchefrage beantworten (Shamela, 59 Fragen).** Hier zählt jede passende Stelle. Anteil der Fragen, bei denen mindestens eine der ersten zehn Stellen die Frage beantwortet:

| | ganze Bibliothek | richtig eingegrenzt |
|---|---|---|
| irgendein Buch beantwortet die Frage | 92 % | 93 % |
| die Antwort stammt aus der gefragten Quelle, etwa dieser Rechtsschule, Epoche oder diesem Gelehrten | 53 % | 93 % |
| nur die 21 Fragen nach einem bestimmten Gelehrten oder Werk: in seinen eigenen Büchern | 10 % | 81 % |

**3. Wie wichtig ist das Sprachmodell? (Shamela, 100 neue Fragen, strenger Test)** Die Fragen sind kürzer und allgemeiner als in Test 1, deshalb sind die Zahlen niedriger. Gesuchte Stelle unter den ersten zehn:

| Frage auf | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | ohne Sprachmodell | im richtigen Buch, alle drei Modelle |
|---|---|---|---|---|---|
| Deutsch | 19 % | 21 % | 18 % | 22 % | 80–87 % |
| Türkisch | 19 % | 24 % | 20 % | **4 %** | 84–90 % |
| Arabisch | 41 % | 42 % | 38 % | 42 % | 91 % |

Die drei Modelle lagen nah beieinander, kein Unterschied zwischen ihnen ist hier gesichert. Türkische Fragen müssen zuerst ins Arabische übersetzt werden.

**Was das heißt:** Auf das richtige Buch, den Verfasser oder das Fachgebiet einzugrenzen hilft weit mehr als ein anderes Sprachmodell. Für einen Überblick die ganze Bibliothek durchsuchen, danach eingrenzen, um einen bestimmten Gelehrten, eine Rechtsschule, eine Epoche oder ein Buch zu lesen. Ein falscher Filter versteckt die richtige Stelle.

**Schwächen dieser Tests:** Die Eingrenzung war immer richtig, es ist also der beste Fall. Die Fragen von Test 1 hat ein Sprachmodell geschrieben (Glimmer), die von Test 2 und 3 ein KI-Assistent (Claude), der in Test 3 die Stelle kannte. Test 2 hat Glimmer bewertet. Ein zweiter Bewerter, Gemma 4 12B, war großzügiger (98 % statt 92 % in der ersten Zeile). Unterschiede von wenigen Punkten können Zufall sein. Kein Gelehrter hat Fragen oder Ergebnisse geprüft. Die Qualität geschriebener Antworten wurde nicht gemessen.

**Bei dir wird es anders sein.** Rechne damit, Modell, Anweisungen und Einstellungen an deinen Rechner und deine Fragen anzupassen. Alle Fragen und Ergebnisse stehen auf [GitHub](https://github.com/maktabati-ai/maktabati-rag/tree/main/results/full_database).

## Stell es dir wie einen Bibliothekar vor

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

## Loslegen

**Unter Windows einrichten:** `Maktabati-Setup.exe` aus der [neuesten Version](https://github.com/maktabati-ai/maktabati-rag/releases/latest) laden und doppelklicken. Python ist schon enthalten. **Linux und Mac:** dort `shamela-search.zip` laden, entpacken und `bash start-linux.sh` starten oder `start-mac.command` doppelklicken. Es öffnet sich eine Seite, auf der du deine Bücher auswählst. Den Rest macht das Programm. Die zweite Bibliothek OpenITI steht auf derselben Seite.

**Lieber mit deiner eigenen KI suchen?** Du brauchst unsere Oberfläche nicht. Das Programm lädt die Bücher, und mit dem Knopf „Mit meiner KI verbinden“ benutzt deine KI genau diese Bücher, zum Beispiel in LM Studio oder Claude Desktop. Kein zweiter Download. [So geht es](docs/ANLEITUNG.de.md#schritt-2-mit-deinem-ki-assistenten-verbinden)

**Die Bibliothek liefert die Stellen, die Deutung kommt vom Sprachmodell.** In unserem kleinen Vergleich fanden zwei KI-Programme zum großen Teil dieselben Stellen, erklärten sie aber unterschiedlich gut. [Was wir beobachtet haben](docs/ANLEITUNG.de.md#lokal-oder-cloud)

**Bücher per Klick auswählen.** Du brauchst nicht alles: Wähle aus Shamela, OpenITI oder beiden. Nimm das klassische Erbe bis 1300 n. H., die frühen Werke bis 600 n. H., nur Hadith und Tafsir, oder hake einzelne Bücher in der Liste an. Die Größe siehst du vor dem Start. [Mehr dazu](docs/ANLEITUNG.de.md#bücher-per-klick-auswählen)

![Die Auswahlseite: oben fertige Zusammenstellungen, darunter die Bücherliste](docs/choose-books.de.jpg)

**Wenig Platz?** `python3 start.py --demo` startet mit dem Koran und 59 bekannten Werken, darunter fünf Tafsire: etwa 0,5 GB Bibliotheksdaten, dazu 2,2 GB für das Suchmodell und die Python-Pakete. Der lokale **MCP-Server** ist dabei, dein eigener Assistent kann ihn benutzen. [So geht es](docs/ANLEITUNG.de.md#wenig-platz-mit-der-kleinen-demo-bibliothek-anfangen)

Die [Online-Demo](https://huggingface.co/spaces/Maktabati/shamela-search) ist nur ein Beispiel auf einem kostenlosen Server ohne Sprachmodell. Daten und Programm sind offen, du kannst dir eine eigene Seite oder App bauen (nicht kommerziell).

**[Schritt-für-Schritt-Anleitung](docs/ANLEITUNG.de.md)**: einrichten, gut suchen und einen lokalen oder Cloud-Assistenten verbinden (Browserseite, MCP, Skill).

Alles läuft offline zu Hause, ohne Cloud-Dienst. Das Menü der Browserseite gibt es auf Deutsch, Englisch, Arabisch und Türkisch.

## Mitmachen

Die Hauptarbeit dieses Projekts sind die **Datenbanken**: die Bücher, fertig umgerechnet in durchsuchbare Vektoren. Damit niemand erst auf einen Entwickler warten muss, geben wir gleich ein Programm dazu, das sofort funktioniert. Es ist **ein Beispiel und nicht das letzte Wort**, und jeder darf es für alle besser machen.

- **Etwas klappt nicht, oder du hast eine Idee?** [Schreib uns auf GitHub](https://github.com/maktabati-ai/maktabati-rag/issues). Dafür musst du nicht programmieren können.
- **Du kannst Python oder HTML?** Ändere die Dateien in [`skill/shamela-search`](skill/shamela-search) und schick uns einen Pull Request. Die Suchseite ist eine einzige Datei, [`page.html`](skill/shamela-search/scripts/page.html), die Suche selbst steht in [`kern.py`](skill/shamela-search/scripts/kern.py). [Worauf es ankommt](CONTRIBUTING.md) (Englisch)
- **Du baust lieber dein eigenes Programm?** Sehr gern. Die Datenbanken liegen auf Hugging Face ([Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2), [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2)), und [Weg 5 der Anleitung](docs/ANLEITUNG.de.md#weg-5-eigenes-programm) zeigt den Anfang. Frei für nicht kommerzielle Nutzung.

## Die wichtigsten Entscheidungen

| Thema | Entscheidung | Grund |
|---|---|---|
| Suchmodell | nvidia/Nemotron-3-Embed-1B-BF16 | beste Ergebnisse in unseren eigenen Tests, vor allem bei klassischem Arabisch, Deutsch, Englisch und Persisch |
| Koran | eine Ayah = ein Eintrag, nie geteilt | Text vom König-Fahd-Komplex Medina (Hafs); in jeder Datenbank enthalten |
| Hadith-Bücher | in 774 klar nummerierten Büchern ein Hadith = ein Eintrag | im Test 79 statt 70 % gefundene Stellen (2.000 Token, Arabisch mit Stichwortsuche) |
| Andere Bücher | etwa 320 Token, höchstens 400 | in allen zwölf Messungen vor 512/50, aber nicht jeder Unterschied ist statistisch klar |
| Überlappung | nur wenn mitten im Satz geschnitten wird | sonst unnötige Wiederholung |
| Buch und Kapitel | als Angabe gespeichert, nicht im Suchtext | im Suchtext brachte es keinen Nutzen |
| Fußnoten | eigene, gekennzeichnete Einträge | fehlten in Version 1 |
| Shamela und OpenITI | getrennte Datenbanken, eine Suche | jeder kann eine wählen oder beide durchsuchen |
| Versionen | 2048 Dimensionen int8 (Standard), 1024 int8 (klein) | Standard ohne messbaren Verlust |

Für OpenITI gelten dieselben Regeln: in 1.150 Werken ein Eintrag je Hadith und in 235 biografischen Werken ein Eintrag je Person.

## Was enthalten ist und was fehlt

Shamela ist eine Auswahl, und diese Auswahl prägt, was eine Suche findet. Ausgezählt sind die 8.587 Bücher:

| | Bücher |
|---|---|
| Hadith-Sammlungen | 1.241 |
| Glaubenslehre (*Aqida*) | 807 |
| Fiqh: hanbalitisch / schafiitisch / malikitisch / hanafitisch | 153 / 90 / 89 / 87 |
| Verfasser mit den meisten Titeln: al-Muallimi / as-Suyuti / Ibn Uthaimin / Ibn Taimiya | 131 / 108 / 108 / 100 |

Außerdem haben wir etwa 120 bekannte Verfasser gesucht. **Kein eigenes Buch** fanden wir zum Beispiel von:

- Zwölfer-Schia: al-Kulaini, asch-Schaich al-Mufid, al-Madschlisi
- Ibaditen: Atfayyisch, Nur ad-Din as-Salimi
- Sufis: Ibn Arabi, asch-Scharani, Ibn Ata Allah
- Moderne: Sayyid Qutb, Hasan al-Banna, al-Qaradawi, Taqi ad-Din an-Nabhani

Manche kommen nur in Büchern über sie oder gegen sie vor. Die Namen haben wir selbst ausgesucht, und andere Schreibweisen können übersehen worden sein. Das ist eine Zählung und kein Urteil über einen Verfasser oder eine Richtung.

### Die zweite Bibliothek: OpenITI

[Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2) enthält 9.507 Werke aus [OpenITI](https://openiti.org). Etwa 2.189 davon stehen auch in Shamela. Dazu kommen 690 persische Werke, schiitische, zaiditische und ibaditische Sammlungen, Ibn Arabi, asch-Scharani und Sayyid Qutbs *Fi Zilal al-Quran*. Lücken bleiben: al-Banna, al-Qaradawi und Taqi ad-Din an-Nabhani haben wir darin nicht gefunden.

**Hilft es, beide zu durchsuchen?** Wir haben 760 gleiche Fragen zu Stellen aus beiden Bibliotheken gestellt, mit Stichwortsuche. So oft stand die gesuchte Stelle unter den ersten zehn:

| Frage auf | Nur Shamela | Nur OpenITI | Beide |
|---|---|---|---|
| Arabisch | 31 % | 36 % | 41 % |
| Deutsch | 19 % | 23 % | 24 % |

Bei Deutsch ist der Vorsprung vor OpenITI allein zu klein, um sicher zu sein. Weißt du, in welcher Bibliothek ein Buch steht, such nur dort: Stellen aus Shamela wurden in Shamela allein zu 40 % gefunden, in beiden zusammen zu 36 %, Stellen aus OpenITI zu 52 % und 46 %. Diese Fragen waren schwerer als die oben, die beiden Tabellen sind also nicht vergleichbar.

**Fachgebiete in OpenITI:** Bei vielen Werken fehlen sie in der Quelle. Wir haben die Lücken gefüllt und alles gekennzeichnet: **S** = vom gleichen Buch in Shamela übernommen (3.930 Werke), **\*** = von einem Sprachmodell vermutet (2.935 Werke, etwa jedes vierte falsch), **✎** = von dir gewählt. 812 Werke haben weiterhin keines.

## Benutzen

[`skill/shamela-search/`](skill/shamela-search) enthält das Suchprogramm mit Browserseite, einen Anschluss für Chatprogramme (MCP) und eine Anleitung, die ein KI-Assistent selbst lesen kann. Getestet auf einem Linux-Rechner und, mit der Demo und kleinen Auswahlen, auf einem Mini-PC mit Windows 11. Es kann auch einen Vers in fünf Tafsiren nachschlagen, nur in einzelnen Werken oder in **deinen eigenen Sammlungen** suchen und für zehn Hadith-Ausgaben in Shamela und acht in OpenITI Überlieferketten und Parallelstellen zeigen. OpenITI-Werke ohne Fachgebiet kannst du selbst einordnen.

Die Daten (Texte, Vektoren, Indexe) liegen auf Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) und [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2). Anleitung für Nutzer: [docs/ANLEITUNG.de.md](docs/ANLEITUNG.de.md).

## Hardware

Ein Rechner zu Hause, keine Cloud: 2 × AMD Radeon AI PRO R9700 (je 32 GB), AMD Ryzen 9 9950X, 128 GB Arbeitsspeicher, Ubuntu 26.04, PyTorch 2.14 mit ROCm 7.2.

| Schritt | Dauer |
|---|---|
| 11.773.526 Vektoren, beide Karten | 13,5 Stunden |
| Suchindex (HNSW), 30 Threads | 33 Minuten |
| Stichwortindex | 20 Minuten |

Zum Suchen ist keine Grafikkarte nötig: 2 bis 6 Sekunden je Suche auf diesem Rechner. Schwächere Rechner sind nicht getestet.

## Bekannte Fallen

- **Seitenreihenfolge:** `pages.jsonl` immer nach `shamela_page_id` sortieren. In der Reihenfolge der Datei sind 1.664 Bücher durcheinander.
- **IDs:** In Version 1 überschrieben sich gleiche IDs, etwa 850.000 Einträge gingen verloren. Jetzt wird vor dem Rechnen geprüft, dass keine ID doppelt ist.
- **Suchindex (HNSW)** erst ganz am Ende bauen.
- **Türkische Fragen** zuerst vom Sprachmodell ins Arabische übersetzen lassen.
- **Leere Bücher:** 6156 und 269 haben schon in der Quelle keinen Text.

## Ablauf

```bash
bash programm/lauf.sh ZIELORDNER        # alles
bash programm/lauf.sh ZIELORDNER 60     # Probe mit 60 Büchern
```

1. `lauf_zerlegen.py`: Bücher und Koran in Einträge zerlegen (Prozessor)
2. `lauf_rechnen.py`: Vektoren rechnen, ein Prozess je Grafikkarte, 8 Einträge auf einmal
3. `lauf_pruefen.py`: jede Datei nachprüfen

Danach in dieser Reihenfolge: `int8_packen.py` und `int8_umpacken.py` (kleine Vektoren), `stichwort_bauen.py` (Stichwortindex), `hnsw_bauen.py` (schneller Index).

Nach einer Unterbrechung denselben Befehl noch einmal starten, fertige Teile bleiben erhalten.

Die Programme erwarten feste Ordner: sich selbst in `~/rag/v2`, die Python-Umgebung in `~/rag/venv`, die Quellen in `~/rag/shamela_quelle` und `~/rag/koran_medina`. Für andere Rechner müssen die Pfade angepasst werden.

## Ordner

- `programm/`: alles, was für den Bau nötig ist. `text.py` enthält die Regeln zum Zerlegen.
- `tests/`: die Versuche, mit denen entschieden wurde. Sie sind Arbeitsstände und nicht aufgeräumt.
- `questions/`: die Testfragen
- `results/`: Rohergebnisse. In `results/full_database/` liegen die der ganzen Bibliothek
- `skill/`: Suchprogramm, Anschluss und Anleitung für KI-Assistenten

Texte und Vektoren liegen nicht hier, dafür sind sie zu groß.

## Quellen

- Shamela: [AuthenticIlm/Shamela4_Full_DB](https://huggingface.co/datasets/AuthenticIlm/Shamela4_Full_DB)
- OpenITI: Ausgabe 2025.1.9 von Zenodo, CC BY-NC-SA 4.0
- Koran: König-Fahd-Komplex Medina, KFGQPC Hafs

## Lizenz

Dieses Projekt ist eine *Sadaqa dschariya*: Jeder soll frei davon Nutzen haben.

- Kostenlos nutzen, weitergeben und darauf aufbauen
- Nicht kommerziell verwenden
- Immer die Quelle nennen: maktabati.ai und die oben genannten Quellen
- Änderungen deutlich kennzeichnen und unter denselben Bedingungen weitergeben

Formal: [CC BY-NC-SA 4.0](LICENSE). Sie gilt für unsere eigene Arbeit. Rechte an den Texten und Ausgaben bleiben bei deren Inhabern.

**Rechteinhaber:** Die Texte stammen aus al-Maktaba al-Shamela. Die Rechte an den Büchern bleiben bei ihren Inhabern. Wer Rechte an einem Buch hat und es hier nicht möchte, kann sich im [Diskussionsbereich](https://huggingface.co/datasets/Maktabati/shamela-v2/discussions) auf Hugging Face melden, dann entfernen wir es.

**Eine Bitte:** Verändert niemals den Wortlaut des Korans.
