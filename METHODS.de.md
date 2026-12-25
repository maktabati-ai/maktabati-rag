# Wie wir gemessen haben und wie du es nachprüfen kannst

[English version](METHODS.md)

Jeder soll unsere Entscheidungen nachvollziehen und Fehler finden können. Hier stehen die Tests, ihre Grenzen und was schiefging. Die Rohergebnisse liegen in [results/](results), die Fragen in [questions/](questions), die Programme in [tests/](tests).

## Woher die Fragen kommen

Ein lokales Sprachmodell (Glimmer 1.5 30B) hat Textstellen aus den Büchern gelesen und dazu Fragen geschrieben. Als richtig gilt die Stelle, aus der die Frage stammt. Die Fragen wurden **nicht** von Gelehrten geschrieben oder geprüft.

„Platz 1“ heißt: Die richtige Stelle stand ganz oben. „Gefunden in 2.000 Token“ heißt: Der Beleg steht in den ersten 2.000 Token der Treffer.

## Ergebnisse

**Suchmodell.** 348 Fragen, 38.479 Abschnitte, Unschärfe etwa ±5 Punkte, Platz 1:

| Modell | Arabisch | Deutsch | Englisch | Persisch | Türkisch |
|---|---|---|---|---|---|
| Nemotron-3-Embed-1B | **81,6 %** | **73,3 %** | **71,3 %** | **72,4 %** | 19,0 % |
| bge-m3 | 73,9 % | 43,4 % | 38,5 % | 61,2 % | 37,9 % |
| arctic-l-v2 | 72,1 % | 45,7 % | 43,7 % | 62,4 % | **41,1 %** |
| nur Stichwortsuche | 71,6 % | nicht getestet | nicht getestet | nicht getestet | nicht getestet |

Bei Arabisch zusammen mit der Stichwortsuche ist der Abstand klein: Nemotron 82,8 %, e5-large 81,0 %. Der klare Vorteil liegt bei Fragen in anderen Sprachen.

**Version 1 gegen Version 2.** 348 Fragen, gleiche Seiten aus 284 Büchern, nur Suche nach Bedeutung, Platz 1. Version 2 ohne Buch und Kapitel im Suchtext, so wie sie jetzt gebaut wird:

| Frage auf | Version 1 | Version 2 |
|---|---|---|
| Arabisch | 32,2 % | 59,8 % |
| Deutsch | 2,9 % | 48,3 % |
| Englisch | 2,3 % | 48,6 % |
| Persisch | 16,4 % | 48,0 % |
| Türkisch | 2,0 % | 11,8 % |

**Länge der Abschnitte.** 714 Fragen aus zufälligen Stellen der Originaltexte, Arabisch mit Stichwortsuche, gefunden in 1.000 / 2.000 / 4.000 Token: alte Regel (512 Token, 50 Überlappung) 77,2 / 84,2 / 89,6 %, neue Regel (etwa 320) 81,5 / 87,1 / 92,3 %. Die neue Regel lag in allen zwölf Messungen vorn, aber nur fünf der zwölf Unterschiede sind statistisch klar oder grenzwertig. In einem früheren Test mit 340 Fragen waren 200, 320 und die alte Regel nicht zu unterscheiden. Dort stammten die Fragen aus den alten Abschnitten.

**Ein Hadith = ein Eintrag.** 485 Fragen, 40 Hadith-Bücher, Arabisch mit Stichwortsuche, gefunden in 2.000 Token: 69,5 % mit normalen Abschnitten, 78,8 % mit der Hadith-Regel. Alle zwölf Unterschiede sind statistisch klar.

**Kleinere Vektoren.** 2048 Dimensionen in int8 zeigten keinen messbaren Verlust gegenüber 16 Bit. Bei 1024 Dimensionen in int8 sank der Anteil richtiger Stellen in den ersten zehn um 1,4 Punkte (Arabisch) bis 4,6 Punkte (Englisch).

**Türkisch.** Direkt gefragt 12,4 % auf Platz 1. Vorher ins Arabische übersetzt 44,5 %.

## Grenzen

- Alle Tests liefen mit kleinen Teilen der Bibliothek. In der ganzen Datenbank gibt es viel mehr ähnliche Stellen, die Werte werden also vermutlich niedriger sein. **Wir messen an der fertigen Datenbank neu und veröffentlichen diese Zahlen.**
- Die Fragen stammen von einem Sprachmodell und sind oft nah am Text. Echte Fragen können schwerer sein.
- Auch eine andere Stelle kann eine Frage richtig beantworten, zählt hier aber als Fehler.
- Die Regeln für Hadith-Bücher wurden nur an Shamela entwickelt und getestet.

## Fehler, die wir gefunden und behoben haben

- **Falsche Seitenreihenfolge.** Bei 1.664 Büchern sind die Seiten in der Quelldatei durcheinander. Das fiel erst nach mehreren Tests auf. Der Modellvergleich lief mit Abschnitten aus Version 1. Der Vergleich von Version 1 und 2, die Längentests und der erste Vergleich 512/320 liefen vor der Korrektur. Der Hadith-Test wurde danach wiederholt.
- **Unfairer erster Längentest.** Die Fragen kamen aus den alten Abschnitten. Deshalb haben wir den Vergleich mit neuen Fragen wiederholt.
- **Zufällige Kapitelangabe.** Hatten zwei Kapitel in einem Abschnitt gleich viel Text, wurde zufällig eines genannt. Jetzt gilt das erste.
- **Falsche Sprachkennzeichen.** Einige arabische Abschnitte sind als persisch oder osmanisch markiert. Das wird nach dem Lauf berichtigt.

## Eingebaute Kontrollen

- Keine ID darf doppelt vorkommen, sonst hält der Lauf an.
- Die Buchstaben jedes Buches werden vor und nach dem Zerlegen gezählt. In den untersuchten Stichproben fehlten nur Zierstriche.
- Kein Abschnitt darf länger als 400 Token sein.
- Der Korantext wird bei jedem Lauf mit einer zweiten Quelle verglichen. Es gibt einen bekannten Unterschied in 52:37, dort steht ein kleiner Buchstabe unten statt oben. Wir verwenden den Text aus Medina.
- Nach sechs erzwungenen Abbrüchen lieferte eine Probe mit 60 Büchern genau dieselben 26.029 Vektoren wie ein ungestörter Lauf.
- `programm/SHA256SUMS` enthält die Prüfsummen der Programme für den Shamela-Lauf. Während des Zerlegens kam eine kleine Korrektur für zu lange Abschnitte dazu. 500 fertige Bücher wurden danach erneut verglichen und waren identisch.

## Selbst nachprüfen

1. Die in der README genannten Quellen herunterladen.
2. `requirements.txt` installieren und die Ordnerpfade anpassen.
3. Die Probe mit 60 Büchern starten und einige Einträge anhand von Band und Seite mit dem gedruckten Buch vergleichen.

Wer einen Fehler findet, sagt uns bitte Bescheid.
