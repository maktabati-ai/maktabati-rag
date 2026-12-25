# Wie wir gemessen haben und wie du es nachprüfen kannst

[English version](METHODS.md)

Jeder soll unsere Entscheidungen nachvollziehen und Fehler finden können. Hier stehen die Tests, ihre Grenzen und was schiefging. Die Rohergebnisse liegen in [results/](results), die Fragen in [questions/](questions), die Programme in [tests/](tests).

## Woher die Fragen kommen

Ein lokales Sprachmodell (Glimmer 1.5 30B) hat Textstellen aus den Büchern gelesen und dazu Fragen geschrieben. Als richtig gilt die Stelle, aus der die Frage stammt. Die Fragen wurden **nicht** von Gelehrten geschrieben oder geprüft.

„Platz 1“ heißt: Die richtige Stelle stand ganz oben. „Gefunden in 2.000 Token“ heißt: Der Beleg steht in den ersten 2.000 Token der Treffer.

## Ergebnisse der kleinen Tests

Mit diesen Tests wurde entschieden, wie die Datenbank gebaut wird.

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

## Ergebnisse mit der ganzen Datenbank

Gemessen am 25. Dezember 2026 mit allen 11.773.526 Einträgen. **Diese Zahlen zählen.** Sie sind viel niedriger als in den kleinen Tests oben, weil es in der ganzen Bibliothek viele ähnliche Stellen gibt.

**So wurde gezählt.** Zu jeder Frage ist eine Stelle vorher bekannt. „Platz 1“ und „Top 10“ sagen, wie oft dieser Wortlaut dort stand, egal in welcher Ausgabe. Eine andere gute Stelle zum gleichen Thema zählt als Fehler. 51 % heißt also **nicht**, dass nur 51 % der Antworten stimmen. Bei 348 Fragen können Unterschiede von wenigen Punkten Zufall sein.

**Suche in der ganzen Bibliothek** (348 Fragen, schneller Index, Platz 1 / Top 10):

| Frage auf | Große Version (2048) | Kleine Version (1024) |
|---|---|---|
| Arabisch | 23 / 49 % | 23 / 48 % |
| Arabisch mit Stichwortsuche | 27 / 51 % | 28 / 52 % |
| Deutsch | 16 / 36 % | 15 / 33 % |
| Englisch | 16 / 34 % | 15 / 31 % |
| Persisch | 17 / 35 % | 18 / 31 % |
| Türkisch | 2 / 4 % | 1 / 3 % |
| Türkisch, ins Arabische übersetzt | 16 / 35 % | 16 / 35 % |

Die kleine Version reicht, wenn man auf Arabisch fragt oder die Frage übersetzen lässt.

**Das Verkleinern kostet fast nichts.** Genaue Suche, Arabisch: 24 / 49 % mit dem 16-Bit-Original, 24 / 49 % mit 2048 int8, 24 / 48 % mit 1024 int8. Der schnelle Index (HNSW) findet 97,4 % der ersten zehn Treffer der genauen 1024er Suche.

**Am meisten hilft es, am richtigen Ort zu suchen.** Hier haben wir dem Programm das richtige Gebiet vorgegeben, das ist also der Bestfall (große Vektoren, genaue Suche, Platz 1 / Top 10):

| Frage auf | Ganze Bibliothek | Richtige Fachgruppe (8 Gruppen) | Richtige Rubrik (40 Rubriken) |
|---|---|---|---|
| Arabisch mit Stichwortsuche | 27 / 52 % | 30 / 61 % | 35 / 69 % |
| Deutsch | 17 / 37 % | 21 / 45 % | 25 / 50 % |
| Englisch | 17 / 36 % | 21 / 43 % | 24 / 50 % |
| Persisch | 18 / 37 % | 22 / 46 % | 25 / 53 % |

**Das Gebiet zu raten schadet aber.** Ein lokales Sprachmodell (Glimmer 1.5 30B) hat die Frage übersetzt und die Fachgruppen selbst gewählt. Bei 20 bis 24 % der Fragen fehlte die richtige Gruppe. 174 Fragen, große Vektoren, Platz 1 / Top 10:

| Art der Suche | Arabisch | Deutsch | Türkisch |
|---|---|---|---|
| Frage wie gestellt | 22 / 49 % | 17 / 40 % | 2 / 5 % |
| Ins Arabische übersetzt | 22 / 50 % | 17 / 43 % | 17 / 38 % |
| **Übersetzt, mit Stichwortsuche** | **25 / 53 %** | **19 / 45 %** | **15 / 40 %** |
| ... nur in den vom Modell gewählten Gruppen | 20 / 46 % | 15 / 37 % | 12 / 33 % |
| ... mit zwei oder drei zusätzlichen Anfragen | 12 / 38 % | 10 / 30 % | 8 / 26 % |

**Unpassende Gebiete ausschließen.** Je 174 Fragen: Nur Sprache, Literatur und Gedichte wegzulassen, außer das Modell nennt sie, änderte nichts Messbares (Arabisch 25 / 54 %, Deutsch 19 / 45 %). Zusätzlich Geschichte und allgemeine Werke wegzulassen verschlechterte das Ergebnis (22 / 50 % und 16 / 40 %).

Auch ein kleiner Bonus für die gewählten Gruppen statt eines harten Filters brachte nichts. Ein Bonus für frühe Werke brachte ebenfalls keinen klaren Gewinn. Er ist Geschmackssache und lässt sich abschalten.

**Genannter Gelehrter: in seinen eigenen Büchern suchen.** Ein Beispiel, keine Statistik: In drei Büchern von al-Ghazali (gest. 505 n. H.) steht der Fachbegriff für *al-masalih al-mursala* an 31 Stellen. Sechs Suchen in der ganzen Bibliothek zeigten keine davon, dieselben sechs nur in diesen Büchern 18, eine einfache Liste aller Fundstellen alle 31.

**Stichwortsuche.** Wörter, die in mehr als 5 % aller Einträge vorkommen, lassen wir weg. Das kostet etwa einen Punkt (27 / 52 statt 28 / 53 %), dauert aber bei 20 gleichzeitigen Suchen 2 bis 3 statt 15 bis 17 Sekunden.

**Längen- und Hadithtest wiederholt.** Beleg in den ersten 2.000 Token, Arabisch mit Stichwortsuche: 44 % bei den 714 Fragen aus zufälligen Stellen, 38 % bei den 485 Hadithfragen. Mit richtiger Rubrik 58 % und 48 %.

**Zitate des Sprachmodells.** In einem unserer Versuche standen 2 von 5 arabischen Zitaten nicht so in der Quelle. Deshalb vergleicht jetzt ein Werkzeug jedes Zitat mit dem Text. Im nächsten Versuch waren alle 6 wörtlich. Das sind Einzelversuche, und geprüft wird nur der Wortlaut.

## Was wir jemandem raten, der jetzt anfängt

1. Tests mit einem kleinen Teil der Bibliothek nicht trauen. Platz 1 auf Arabisch fiel in der ganzen von 60 % auf 23 %.
2. Die Frage vom Sprachmodell ins Arabische übersetzen lassen und Bedeutung mit Stichwörtern verbinden.
3. Nur nach dem eingrenzen, was sicher bekannt ist: genannter Gelehrter, Buch, Rechtsschule oder Zeit. Das Gebiet nie vom Modell raten lassen.
4. Für „alles, was X zu Y sagt“ zusätzlich alle Fundstellen in seinen Büchern auflisten.
5. Mehrteilige Fragen zerlegen und jeden Teil einzeln suchen.
6. Bei sehr allgemeinen Fragen zuerst zurückfragen.
7. Jedes Zitat vom Programm am Text prüfen lassen.
8. Erst nach dem Rechnen verkleinern: int8 mit 1024 Dimensionen braucht ein Viertel des Platzes von 2048 in 16 Bit und verliert wenig, vor allem auf Arabisch.

## Grenzen

- Die Sammlung ist eine Auswahl von Shamela. Manche Verfasser und Richtungen fehlen. Eine Mehrheit unter den Treffern ist keine Mehrheit unter den Gelehrten.
- Die Tests, mit denen Modell, Länge und Hadith-Regel entschieden wurden, liefen mit kleinen Teilen der Bibliothek. Was man erwarten kann, zeigen nur die Ergebnisse mit der ganzen Datenbank.
- Die Fragen stammen von einem Sprachmodell und sind oft nah am Text. Echte Fragen können schwerer sein.
- Auch eine andere Stelle kann eine Frage richtig beantworten, zählt hier aber als Fehler.
- Die Regeln für Hadith-Bücher wurden nur an Shamela entwickelt und getestet.

## Fehler, die wir gefunden und behoben haben

- **Falsche Seitenreihenfolge.** Bei 1.664 Büchern sind die Seiten in der Quelldatei durcheinander. Das fiel erst nach mehreren Tests auf. Der Modellvergleich lief mit Abschnitten aus Version 1. Der Vergleich von Version 1 und 2, die Längentests und der erste Vergleich 512/320 liefen vor der Korrektur. Der Hadith-Test wurde danach wiederholt.
- **Unfairer erster Längentest.** Die Fragen kamen aus den alten Abschnitten. Deshalb haben wir den Vergleich mit neuen Fragen wiederholt.
- **Zufällige Kapitelangabe.** Hatten zwei Kapitel in einem Abschnitt gleich viel Text, wurde zufällig eines genannt. Jetzt gilt das erste.
- **Falsche Sprachkennzeichen.** Einige arabische Abschnitte sind als persisch oder osmanisch markiert. Nach dem Lauf berichtigt: 99 Kennzeichen, jedes einzeln angesehen. Kurze persische Fußnoten können noch als arabisch gelten.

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
