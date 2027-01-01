# So ist die Datenbank gebaut

[← Zurück zur Startseite](../README.de.md)

**Stand 26.12.2026:** Beide Bibliotheken sind fertig und geprüft: Shamela (8.587 Bücher, 11.773.526 Einträge, gerechnet in 13,5 Stunden auf zwei AMD R9700) und OpenITI (9.507 Werke, 7.852.978 Einträge, 9 Stunden 14 Minuten). Das Suchprogramm kann beide zusammen durchsuchen. Suchprogramm und KI-Skill gibt es in einer ersten Fassung, getestet auf einem Linux-Rechner und, mit der Demo und kleinen Auswahlen, auf einem Mini-PC mit Windows 11. Wie alles getestet wurde, mit Grenzen und Fehlern: **[METHODS.de.md](../METHODS.de.md)**.

> ## ⚠️ Du brauchst genau dieses Suchmodell (Embedding-Modell)
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Ohne dieses Modell funktioniert die Suche nach Bedeutung nicht.** Alle Bücher wurden damit in Zahlen (Vektoren) umgewandelt, und deine Frage muss mit demselben Modell umgewandelt werden. Mit einem anderen Embedding-Modell kommt keine Fehlermeldung, sondern **nur unsinnige Treffer**. Es ist ein eigener Download (2,2 GB) und nicht in diesem Datensatz enthalten. Vor jede Frage gehört `query: `.
>
> Nicht verwechseln mit dem *Sprachmodell*, das Antworten schreibt. Das ist freiwillig und frei wählbar.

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

## Benutzen

[`skill/shamela-search/`](../skill/shamela-search) enthält das Suchprogramm mit Browserseite, einen Anschluss für Chatprogramme (MCP) und eine Anleitung, die ein KI-Assistent selbst lesen kann. Getestet auf einem Linux-Rechner und, mit der Demo und kleinen Auswahlen, auf einem Mini-PC mit Windows 11. Es kann auch einen Vers in fünf Tafsiren nachschlagen, nur in einzelnen Werken oder in **deinen eigenen Sammlungen** suchen und für zehn Hadith-Ausgaben in Shamela und acht in OpenITI Überlieferketten und Parallelstellen zeigen. OpenITI-Werke ohne Fachgebiet kannst du selbst einordnen.

Die Daten (Texte, Vektoren, Indexe) liegen auf Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) und [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2). Anleitung für Nutzer: [docs/ANLEITUNG.de.md](ANLEITUNG.de.md).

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
