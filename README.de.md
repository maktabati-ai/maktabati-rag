# maktabati-rag

Wie die Vektordatenbanken von [maktabati.ai](https://maktabati.ai) gebaut werden (Version 2, Dezember 2026).

[English version](README.md)

**Ziel:** Eine offene, nicht kommerzielle Bibliothek islamischer Texte, die jeder offline auf dem eigenen Rechner durchsuchen kann. صدقة جارية

**Stand 25.12.2026:** Shamela ist fertig und geprüft (11.773.526 Einträge, gerechnet in 13,5 Stunden auf zwei AMD R9700). Suchprogramm und KI-Skill gibt es als Entwurf. OpenITI folgt danach. Wie alles getestet wurde, mit Grenzen und Fehlern: **[METHODS.de.md](METHODS.de.md)**.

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
| Shamela und OpenITI | getrennte Datenbanken | jeder soll wählen können |
| Versionen | 2048 Dimensionen int8 (Standard), 1024 int8 (klein) | Standard ohne messbaren Verlust |

Die Regeln für Hadithe und Abschnitte sind bisher nur für Shamela festgelegt. OpenITI wird gesondert entschieden.

## Was man erwarten kann

Ganze Bibliothek, Frage von einem lokalen Sprachmodell ins Arabische übersetzt, mit Stichwortsuche. So oft wurde eine bestimmte, vorher bekannte Stelle gefunden:

| Frage auf | Platz 1 | Top 10 |
|---|---|---|
| Arabisch | 25 % | 53 % |
| Deutsch | 19 % | 45 % |
| Türkisch | 15 % | 40 % |

Andere gute Stellen zählen als Fehler. Ist die richtige Rubrik bekannt, sind es bei arabischen Fragen 69 % unter den ersten zehn. Alle Zahlen und was wir gelernt haben: [METHODS.de.md](METHODS.de.md).

**Wichtig:** Die Sammlung ist eine Auswahl von Shamela. Manche Verfasser und Richtungen fehlen. Eine Mehrheit unter den Treffern ist keine Mehrheit unter den Gelehrten.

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

**Eine zweite Datenbank mit Texten aus [OpenITI](https://openiti.org) ist geplant und wird später hochgeladen**, getrennt von dieser. Ihr Verzeichnis nennt 9.539 Dateien, viele davon ebenfalls aus Shamela. Es enthält schiitische, zaiditische und ibaditische Sammlungen, Ibn Arabi, asch-Scharani und Sayyid Qutbs *Fi Zilal al-Quran*. Auch dort bleiben Lücken: al-Banna, al-Qaradawi und Taqi ad-Din an-Nabhani haben wir darin nicht gefunden.

## Benutzen

[`skill/shamela-search/`](skill/shamela-search) enthält das Suchprogramm mit Browserseite, einen Anschluss für Chatprogramme (MCP) und eine Anleitung, die ein KI-Assistent selbst lesen kann. Bisher nur auf einem Linux-Rechner getestet. Es kann auch einen Vers in fünf Tafsiren nachschlagen, nur in einzelnen Werken suchen und für zehn Hadith-Ausgaben Überlieferketten und Parallelstellen zeigen.

Die Daten (Texte, Vektoren, Indexe) liegen auf Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2). Anleitung für Nutzer: [docs/ANLEITUNG.de.md](docs/ANLEITUNG.de.md).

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
