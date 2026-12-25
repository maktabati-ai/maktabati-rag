# Shamela mit deinem Sprachmodell benutzen

Stand: 25.12.2026, Entwurf. Getestet nur auf einem Linux-Rechner mit dem lokalen Modell Glimmer.

Die Daten liegen auf Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2).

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
| Suchmodell Nemotron-3-Embed-1B | eigener Download |
| Ketten und Überlieferer (freiwillig) | 57 MB |
| Suchprogramm | sehr klein |

Wichtig: Die Fragen müssen mit **demselben** Suchmodell umgewandelt werden wie die Bücher. Mit einem anderen Modell passen die Zahlen nicht zusammen. Als Sprachmodell für die Antwort geht dagegen jedes, das Werkzeuge benutzen kann.

Eine Grafikkarte ist nicht nötig. Ohne sie dauerte eine Suche auf unserem Rechner (AMD Ryzen 9 9950X, 128 GB Speicher) 2 bis 6 Sekunden. Auf schwächeren Rechnern dauert es länger, das ist noch nicht getestet. Das Suchprogramm belegte etwa 14 GB Arbeitsspeicher.

Gerechnet wurde die Datenbank auf zwei AMD Radeon AI PRO R9700 (je 32 GB) in 13,5 Stunden. Das muss niemand wiederholen.

## Schritt 1: Suchprogramm einrichten und starten

Alle Schritte mit Befehlen stehen in [setup.md](../skill/shamela-search/references/setup.md) (Englisch). Kurz gesagt: Daten herunterladen, `prepare.py` einmal ausführen, dann im Ordner `skill/shamela-search/scripts`:

```bash
python server.py
```

Danach die Seite http://127.0.0.1:8600 öffnen. Beenden mit Strg+C.

## Schritt 2: Sprachmodell anschließen

**Weg A: Programm mit MCP.** MCP ist eine gemeinsame Steckdose für Werkzeuge. In den Einstellungen für MCP-Server trägst du ein:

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

Der Anschluss muss auf demselben Rechner laufen wie das Suchprogramm.

**Weg B: eigenes Programm ohne MCP.** Das Programm schickt die Frage an `http://127.0.0.1:8600/api/suche` und gibt die Stellen an das Sprachmodell weiter:

```json
{"frage": "شروط العمل بالمصلحة المرسلة", "anzahl": 8, "epochen": ["h0001_0300", "h0301_0600"]}
```

**Weg C: von Hand.** Auf der Browserseite suchen, passende Stellen kopieren und zusammen mit dem Prompt in dein Sprachmodell einfügen.

**Weg D: Antwort direkt auf der Browserseite.** Nach der Suche auf „Antwort aus diesen Stellen schreiben“ tippen. Das lokale Sprachmodell braucht dafür etwa 45 Sekunden. Rückfragen kann diese Seite noch nicht. Zum Weiterdiskutieren Weg A nehmen.

### Welches Sprachmodell geht?

- **Lokales Modell:** alles bleibt auf deinem Rechner. Das Programm muss MCP und Werkzeuge unterstützen.
- **Claude Desktop, Claude Code, ChatGPT-Desktop-App, Codex:** können laut Hersteller lokale MCP-Werkzeuge starten. Mit unserem Anschluss noch nicht getestet.
- **ChatGPT im Browser:** erreicht deinen Rechner nicht direkt. Laut OpenAI-Hilfe (gelesen am 25.12.2026) gibt es eigene Anschlüsse dort für Business, Enterprise und Edu, über eine öffentliche HTTPS-Adresse oder einen gesicherten Tunnel. Unser Anschluss kann das noch nicht.
- **Datenschutz:** Bei Claude, ChatGPT und Codex gehen deine Frage und die gefundenen Stellen an den Anbieter. Die Datenbank selbst bleibt bei dir.

Kein Modell muss dafür trainiert (feingetunt) werden.

## Schritt 3: Den fertigen Prompt eintragen

Er steht in [answer_rules.txt](../skill/shamela-search/references/answer_rules.txt). Den ganzen Text in das Feld „System-Prompt“ oder „Anweisungen“ kopieren. Manche Programme übernehmen ihn über MCP von selbst, darauf solltest du dich aber nicht verlassen.

Die wichtigsten Regeln darin:
- nur aus gefundenen Stellen antworten, nie aus dem Gedächtnis
- mehrteilige Fragen zerlegen und einzeln auf Arabisch suchen
- jede Aussage mit Werk, Verfasser und Fundstelle belegen
- verschiedene Meinungen nebeneinander zeigen, kein eigenes Urteil
- jedes arabische Zitat vor der Antwort am Original prüfen
- „nicht gefunden“ ehrlich sagen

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

### So fragst du am besten

- **Gelehrten oder Buch nennen.** Beispiel al-Ghazali und Masalih al-Mursala: Sechs Suchen in der ganzen Bibliothek fanden keine der 31 Stellen, an denen das Fachwort in drei seiner Bücher steht. Nur in seinen Büchern gesucht: 18. Mit der Fundstellenliste: alle 31. (Ein einzelnes Beispiel.)
- **Nach einem Vers oder Koranwort fragen:** Das Programm schlägt den Vers zusätzlich in fünf festen Tafsiren nach (at-Tabari, al-Baghawi, ar-Razi, al-Qurtubi, Ibn Kathir) und sucht dort auch das eigene Ergebnis des Verfassers. Die Liste steht in `scripts/tafsirs.json` und lässt sich ändern. Der Block erscheint nicht, wenn du ein Gebiet, eine Epoche oder einzelne Werke gewählt hast.
- **Kette und Parallelstellen:** Bei Hadithen aus zehn Ausgaben (al-Buchari, Muslim, Abu Dawud, at-Tirmidhi, an-Nasaʾi, Muwatta, at-Tayalisi, Ibn al-Dscharud) gibt es diesen Knopf. Er zeigt die Überlieferer und andere Stellen mit demselben Hadith. Ein Name lässt sich antippen, dann erscheinen die Urteile der Kritiker mit Quelle. Die Zuordnung ist automatisch und kann Fehler enthalten. Ibn Madscha und Musnad Ahmad fehlen.
- **Einzelne Werke auswählen:** Auf der Seite unter „Einzelne Werke auswählen“ nach Titel oder Verfasser suchen, auch ungefähr in lateinischer Schrift (Tabari, Buchari), oder eine Rubrik durchblättern. Dann wird nur in diesen Werken gesucht.
- **Rechtsschule, Zeit oder Lage nennen**, wenn sie wichtig ist.
- Bei sehr allgemeinen Fragen fragt das Sprachmodell zurück.

## Grenzen

- Die Sammlung ist eine Auswahl von Shamela. Manche Verfasser und Richtungen fehlen. Eine Mehrheit unter den Treffern ist keine Mehrheit unter den Gelehrten.
- Ein Sprachmodell kann auch mit guten Stellen falsch folgern. In einem Test ohne Zitatprüfung standen 2 von 5 Zitaten nicht so in der Quelle. Mit Prüfung waren es in einem Test 6 von 6 richtig. Das sind einzelne Versuche, kein Beweis.
- Die Prüfung bestätigt nur den Wortlaut, nicht die Übersetzung und nicht die Deutung.
- Anmerkungen moderner Herausgeber können im Haupttext stehen.
- Das Programm gibt keine Fatwa. Jede wichtige Stelle im Original nachlesen, persönliche Fragen an einen Gelehrten.
