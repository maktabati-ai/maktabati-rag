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

**Eingrenzen auf jede Art, die das Programm bietet (26. Dezember 2026).** Gleicher strenger Test mit dem Suchprogramm selbst, richtiger Filter vorgegeben, arabische Fragen, Platz 1 / Top 10. Diesmal auch für OpenITI:

| Wo gesucht wurde | Shamela, Bedeutung + Stichwort | Shamela, nur Bedeutung | Shamela, deutsche Frage | OpenITI, Bedeutung + Stichwort |
|---|---|---|---|---|
| ganze Bibliothek | 27 / 51 % | 23 / 49 % | 16 / 36 % | 24 / 51 % |
| Epoche | 36 / 66 % | 33 / 61 % | 23 / 50 % | 32 / 66 % |
| Fachgebiet | 35 / 69 % | 33 / 62 % | 25 / 50 % | 33 / 67 % |
| Fachgebiet und Epoche | 47 / 80 % | 41 / 75 % | 31 / 64 % | 42 / 76 % |
| Bücher des Verfassers | 60 / 89 % | 56 / 85 % | 46 / 78 % | 62 / 87 % |
| das Buch | 68 / 90 % | 63 / 88 % | 55 / 82 % | 65 / 89 % |

348 Fragen für Shamela, 360 für arabische Werke in OpenITI (11 dieser Fragen betreffen Bücher ohne Fachgebiet und zählen dort als Fehler). Bei persischen Werken (57 Fragen, fast nur Gedichte) stieg der Wert für die ersten zehn im richtigen Buch von 40 auf 61 %.

**Recherchefragen statt einer festen Stelle (26. Dezember 2026).** 59 Fragen, wie sie ein Leser stellen würde: 16 zu einer Rechtsschule, 13 zu einem Gelehrten, 8 zu einer Epoche, 14 zu einem Fachgebiet, 8 zu einem einzelnen Werk. Fragen und Filter hat ein KI-Assistent (Claude) vor der Suche geschrieben und danach nicht geändert. Glimmer hat jede Stelle benotet, ohne zu sehen, wie sie gefunden wurde: 2 = beantwortet die Frage, 1 = gleiches Thema, 0 = passt nicht. 40 davon hat Claude vorher getrennt benotet; bei „beantwortet oder nicht“ stimmten beide in 37 überein. Anteil der Fragen mit einer Stelle, die sie beantwortet, arabisch, Bedeutung und Stichwort, Platz 1 / Top 3 / Top 10:

| | ganze Bibliothek | eingegrenzt |
|---|---|---|
| aus irgendeinem Buch | 59 / 86 / 92 % | 63 / 85 / 93 % |
| aus der gefragten Quelle | 10 / 31 / 53 % | 63 / 85 / 93 % |
| 21 Fragen zu einem Gelehrten oder Werk, aus seinen eigenen Büchern | 0 / 0 / 10 % | 43 / 62 / 81 % |

Für einen Überblick brachte das Eingrenzen also keinen messbaren Gewinn. Der Gewinn liegt darin, die Quelle selbst zu lesen. Die zweite Zeile haben wir nach dem ersten Ergebnis hinzugenommen, weil ein modernes Buch über die Ansicht eines Gelehrten nicht sein eigener Text ist. Die Suche nur nach Bedeutung brachte öfter eine Antwort auf Platz 1 (78 statt 59 % in der ganzen Bibliothek); im strengen Test half die Stichwortsuche. Die Fragen betreffen meist bekannte Themen, geprüft hat ein Sprachmodell, und 59 Fragen sind wenige.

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

**Wie wichtig ist das Sprachmodell? (26. Dezember 2026)** Es übersetzt die Frage und wählt Suchwörter. Wir haben drei Modelle in zwei strengen Tests in der ganzen Bibliothek verglichen, Bedeutung plus Stichwort. Für den zweiten Test hat ein KI-Assistent (Claude) 100 neue Fragen in je drei Sprachen geschrieben, zu zufällig gezogenen Stellen, höchstens eine je Buch. 125 wurden gezogen, 25 ausgelassen, weil sie nur aus Registern, Fußnoten, Handschriftenlisten oder Wort-für-Wort-Grammatik bestanden. Alle Fragen standen vor der Suche fest. Platz 1 / Top 10:

| | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | ohne Sprachmodell |
|---|---|---|---|---|
| Test A, 174 Fragen, Deutsch | 18 / 44 % | 17 / 39 % | 13 / 34 % | |
| Test A, Türkisch | 14 / 40 % | 16 / 39 % | 12 / 35 % | |
| Test A, Arabisch | 26 / 52 % | 25 / 53 % | 23 / 48 % | |
| Test B, 100 Fragen, Deutsch | 6 / 19 % | 9 / 21 % | 5 / 18 % | 6 / 22 % |
| Test B, Türkisch | 7 / 19 % | 8 / 24 % | 7 / 20 % | 2 / 4 % |
| Test B, Arabisch | 17 / 41 % | 18 / 42 % | 16 / 38 % | 18 / 42 % |

Test A war nicht ganz fair: Glimmer hatte diese Fragen selbst geschrieben und durfte vorher nachdenken, die Gemma-Modelle nicht. Seine Werte weichen um einen Punkt von der älteren Tabelle weiter oben ab, weil wir ihn neu gerechnet haben. In Test B hat kein Modell nachgedacht. Glimmer mit Nachdenken fand dort 23 / 22 / 43 % (Deutsch / Türkisch / Arabisch) in den Top 10 statt 19 / 19 / 41 %. In Test A war nur der Abstand zwischen Glimmer und Gemma 4 12B auf Deutsch deutlich (10 Punkte, 95-%-Bereich 3 bis 17). In Test B war kein Unterschied zwischen den Modellen gesichert.

**Eingrenzen machte einen weit größeren Unterschied.** Noch einmal Test B, jetzt nur am richtigen Ort gesucht, nur Bedeutung, Top 10:

| Frage auf | Wo | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | ohne Sprachmodell |
|---|---|---|---|---|---|
| Deutsch | richtiges Fachgebiet | 36 % | 41 % | 37 % | 31 % |
| Deutsch | richtiges Buch | 87 % | 85 % | 80 % | 80 % |
| Türkisch | richtiges Fachgebiet | 36 % | 45 % | 39 % | 9 % |
| Türkisch | richtiges Buch | 85 % | 90 % | 84 % | 33 % |
| Arabisch | richtiges Fachgebiet | 54 % | 56 % | 55 % | 56 % |
| Arabisch | richtiges Buch | 91 % | 91 % | 91 % | 91 % |

Welches dieser Modelle man nimmt, war für das Finden von Stellen also wenig wichtig, der richtige Suchort dagegen sehr. Türkisch braucht die Übersetzung. Kleinere Modelle haben wir nicht getestet, und wie gut die Modelle Antworten schreiben, haben wir nicht gemessen.

**Gilt das auch für OpenITI?** Den Gewinn durch Eingrenzen haben wir an den arabischen Werken in OpenITI selbst gemessen, er ist fast gleich groß wie bei Shamela. Die Recherchefragen und den Vergleich der Sprachmodelle haben wir nur mit Shamela gemacht. Wir erwarten bei den arabischen Werken in OpenITI dasselbe Bild, weil die Suche gleich arbeitet, haben es aber nicht nachgemessen. Für die persischen Werke gilt das nicht: Sie werden schlechter gefunden, und das Eingrenzen haben wir dort nicht getestet.

**Alle drei Modelle raten das Fachgebiet schlecht.** Die richtige Gebietsgruppe war in Test A nur bei 68 bis 78 % unter ihrer Auswahl. Nur in den gewählten Gruppen zu suchen machte die Treffer bei jedem Modell und in jeder Sprache schlechter (zum Beispiel Glimmer, Deutsch: 37 statt 44 %). Filter sollten von dir kommen, nicht geraten werden.

**Ein zweiter Bewerter für die Recherchefragen.** Gemma 4 12B hat dieselben 1.814 Stellen benotet. Bei „beantwortet oder nicht“ stimmte es in 84 % mit Glimmer überein. Es war großzügiger: irgendein Buch 98 % (Glimmer 92 %) in der ganzen Bibliothek, aus der gefragten Quelle 54 % (53 %) in der ganzen Bibliothek und 98 % (93 %) eingegrenzt. Die Höhe der Zahlen hängt also vom Bewerter ab, der Gewinn durch Eingrenzen nicht.

### Schwächen unserer Methode

Bitte lies die Zahlen als Hinweis, dass die Suche in ihrer Grundfunktion zuverlässig arbeitet, nicht als absolutes Maß für die Qualität.

- **Auswahl.** In den strengen Tests wurde zuerst eine Stelle ausgewählt und dann die Frage dazu geschrieben. Wer fragte, kannte die Antwort, und es gibt sicher eine. Echte Fragen sind anders.
- **Nur eine Stelle zählt.** Eine andere Stelle kann die Frage besser beantworten und zählt trotzdem als Fehler. Wie oft das vorkommt, wissen wir nicht.
- **Die Filter waren immer richtig.** Im Alltag kann man das falsche Buch oder Gebiet wählen, dann ist die richtige Stelle versteckt.
- **Sprachmodelle haben die Fragen geschrieben und den Recherchetest bewertet.** Kein Gelehrter hat Fragen, Stellen oder Noten geprüft.
- **Wenige Fragen.** Bei 100 Fragen beträgt die Unsicherheit bis zu 10 Punkte, bei 59 bis zu 13.
- **Nicht gemessen:** ob die beste Belegstelle gefunden wurde, ob eine geschriebene Antwort stimmt und wie gut die Suche bei echten Nutzern arbeitet.

Die echte Qualität können nur Menschen beurteilen, die eigene Fragen stellen und die Quellen kennen. Ein besserer Test nähme die Abhandlung eines anerkannten Gelehrten, stellte ihre Fragen und prüfte, ob die Suche dieselben Belegstellen findet. Das haben wir nicht gemacht. Wenn du es tust, teile uns bitte das Ergebnis mit.

Alle Fragen mit ihren Zielstellen, die ausgelassenen Stellen, die Skripte und die Rohergebnisse stehen in [questions/](questions), [tests/full_database/](tests/full_database) und [results/full_database/](results/full_database).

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
