# Suchqualität und Umfang

[← Zurück zur Startseite](../README.de.md)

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
