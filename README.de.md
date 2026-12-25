# maktabati-rag

Wie die Vektordatenbanken von [maktabati.ai](https://maktabati.ai) gebaut werden (Version 2, Dezember 2026).

[English version](README.md)

**Ziel:** Eine offene, nicht kommerzielle Bibliothek islamischer Texte, die jeder offline auf dem eigenen Rechner durchsuchen kann. صدقة جارية

**Stand 25.12.2026:** Shamela wird gerade gerechnet (11.773.526 Einträge). OpenITI folgt danach. Wie alles getestet wurde, mit Grenzen und Fehlern: **[METHODS.de.md](METHODS.de.md)**.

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

## Bekannte Fallen

- **Seitenreihenfolge:** `pages.jsonl` immer nach `shamela_page_id` sortieren. In der Reihenfolge der Datei sind 1.664 Bücher durcheinander.
- **IDs:** In Version 1 überschrieben sich gleiche IDs, etwa 850.000 Einträge gingen verloren. Jetzt wird vor dem Rechnen geprüft, dass keine ID doppelt ist.
- **Suchindex (HNSW)** erst ganz am Ende bauen.
- **Türkische Fragen** zuerst vom Sprachmodell ins Arabische übersetzen lassen.
- **Leere Bücher:** 6156 und 269 haben schon in der Quelle keinen Text.
- **Sprachkennzeichen:** Einzelne arabische Abschnitte tragen in `passage_language` noch fälschlich `fa` oder `ota`. Wird nach dem Lauf berichtigt.

## Ablauf

```bash
bash programm/lauf.sh ZIELORDNER        # alles
bash programm/lauf.sh ZIELORDNER 60     # Probe mit 60 Büchern
```

1. `lauf_zerlegen.py`: Bücher und Koran in Einträge zerlegen (Prozessor)
2. `lauf_rechnen.py`: Vektoren rechnen, ein Prozess je Grafikkarte, 8 Einträge auf einmal
3. `lauf_pruefen.py`: jede Datei nachprüfen

Nach einer Unterbrechung denselben Befehl noch einmal starten, fertige Teile bleiben erhalten.

Die Programme erwarten feste Ordner: sich selbst in `~/rag/v2`, die Python-Umgebung in `~/rag/venv`, die Quellen in `~/rag/shamela_quelle` und `~/rag/koran_medina`. Für andere Rechner müssen die Pfade angepasst werden.

## Ordner

- `programm/`: alles, was für den Bau nötig ist. `text.py` enthält die Regeln zum Zerlegen.
- `tests/`: die Versuche, mit denen entschieden wurde. Sie sind Arbeitsstände und nicht aufgeräumt.
- `questions/`: die Testfragen
- `results/`: Rohergebnisse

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

**Eine Bitte:** Verändert niemals den Wortlaut des Korans.
