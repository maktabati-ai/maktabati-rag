<div align="center">

# Maktabati · مكتبتي

**Tausende islamische Originalwerke durchsuchen: nach Bedeutung, offline, kostenlos.**

[Herunterladen](https://github.com/maktabati-ai/maktabati-rag/releases/latest) · [Online-Demo](https://huggingface.co/spaces/Maktabati/shamela-search) · [Anleitung](docs/ANLEITUNG.de.md) · [Webseite](https://maktabati.ai/de/) · [English](README.md)

</div>

> [!IMPORTANT]
> **Das ist nur ein Suchprogramm, keine Übersetzung.**
> - **Stell deine Frage auf Arabisch.** Kannst du kein Arabisch, lass sie vorher übersetzen.
> - **Die Treffer sind Originaltexte**, meist arabisch, teils persisch. Übersetzen musst du sie selbst.
> - Es gibt keine Fatwas. Bitte jede Stelle im Original prüfen.
>
> **Mit einem Sprachmodell geht es in deiner Sprache:** [Verbinde deine KI](#mit-deiner-eigenen-ki-verbinden). Sie überträgt deine Frage ins Arabische und erklärt dir die Treffer. Zum Ausprobieren gibt es die Demo als MCP-Server: `https://maktabati-shamela-search.hf.space/mcp`

<div align="center">

<img src="docs/search-page.de.jpg" alt="Die Suchseite: oben das Suchfeld, darunter Beispiele zum Ausprobieren" width="860">

</div>

Du stellst eine Frage und bekommst die passenden Stellen aus den Büchern, jede mit Verfasser, Todesjahr, Band und Seite, soweit die Quelle sie angibt. Durchsucht werden zwei Bibliotheken: **Shamela** (8.587 Bücher) und **OpenITI** (9.507 Werke), dazu der vollständige Koran. صدقة جارية

- **Suche nach Bedeutung und Stichwort.** Sie findet auch Stellen, die anders formuliert sind als deine Frage.
- **Eingrenzen** nach Fachgebiet, Rechtsschule, Epoche, Verfasser, Buch oder eigener Sammlung.
- **Nur im Koran suchen.** Ein Knopf genügt, dann wird allein der Korantext durchsucht, ohne Bücher und Tafsire. [So geht es](docs/ANLEITUNG.de.md#nur-im-koran-suchen)
- **Tafsir und Hadith.** Ein Vers in fünf Tafsiren, Überlieferketten und Parallelstellen für zehn Hadith-Ausgaben in Shamela und acht in OpenITI.
- **Bleibt bei dir.** Die Suche läuft auf deinem Rechner, ohne Cloud und ohne Grafikkarte.

## Loslegen

| Dein Rechner | Datei aus der [neuesten Version](https://github.com/maktabati-ai/maktabati-rag/releases/latest) | So startest du |
|---|---|---|
| **Windows** | `Maktabati-Setup.exe` | doppelklicken, Python ist schon enthalten |
| **Mac** | `shamela-search.zip` | entpacken, `start-mac.command` doppelklicken |
| **Linux** | `shamela-search.zip` | entpacken, `bash start-linux.sh` |

> **Hinweis:** Die neue Oberfläche und der Knopf „Nur im Koran suchen“ sind schon in der [Online-Demo](https://huggingface.co/spaces/Maktabati/shamela-search). Im Programm zum Herunterladen (2.1.3) kommen sie mit der nächsten Version, sobald sie unter Windows getestet sind.

Danach öffnet sich eine Seite, auf der du deine Bücher auswählst. Die Größe siehst du vor dem Start, den Rest macht das Programm. [Mehr zur Auswahl](docs/ANLEITUNG.de.md#bücher-per-klick-auswählen)

![Die Auswahlseite: oben fertige Zusammenstellungen, darunter die Bücherliste](docs/choose-books.de.jpg)

**Wenig Platz?** `python3 start.py --demo` lädt nur den Koran und 59 bekannte Werke: etwa 0,5 GB, dazu 2,2 GB für das Suchmodell und die Python-Pakete. [So geht es](docs/ANLEITUNG.de.md#wenig-platz-mit-der-kleinen-demo-bibliothek-anfangen)

Getestet ist das Programm auf einem Linux-Rechner und, mit der Demo und kleinen Auswahlen, auf einem Mini-PC mit Windows 11. Auf einem Mac ist es noch nicht getestet. Die Browserseite gibt es auf Deutsch, Englisch, Arabisch und Türkisch.

## Gut suchen

1. **Auf Arabisch fragen.** Ohne Sprachmodell stand die gesuchte Stelle in unserem Test bei arabischen Fragen in 42 % der Fälle unter den ersten zehn, bei deutschen in 22 % und bei türkischen nur in 4 %.
2. **Erst breit, dann eng.** Die ganze Bibliothek gibt den Überblick. Danach auf das Buch, den Verfasser oder das Fachgebiet eingrenzen.
3. **Im Original prüfen.** Jede Stelle hat eine Fundstelle zum Nachschlagen.

Wie viel das Eingrenzen bringt, zeigt ein anderer strenger Test mit arabischen Fragen an Shamela. So oft stand die eine gesuchte Stelle unter den ersten zehn Treffern:

| ganze Bibliothek | richtiges Fachgebiet | richtiger Verfasser | richtiges Buch |
|---|---|---|---|
| 51 % | 69 % | 89 % | 90 % |

Das ist ein Hinweis und kein absolutes Maß für die Qualität. [Alle Zahlen, Grenzen und was in der Sammlung fehlt](docs/QUALITAET.de.md)

## Mit deiner eigenen KI verbinden

Das Suchprogramm übersetzt nicht, ein Sprachmodell schon: Es überträgt deine Frage ins Arabische, sucht, liest die Stellen und erklärt sie in deiner Sprache. Das ist freiwillig, die Suche funktioniert auch ohne.

**Sofort ausprobieren, ohne Installation:** Trage diese Adresse in einem KI-Programm ein, das MCP-Server über eine Adresse annimmt. Eine Anmeldung ist nicht nötig.

```
https://maktabati-shamela-search.hf.space/mcp
```

Dahinter steht die kleine Demo mit 59 Werken und dem Koran. Sie ist ein Testangebot und kann langsam sein. Wird sie nicht benutzt, schläft sie: Dann einmal die [Demo-Seite](https://huggingface.co/spaces/Maktabati/shamela-search) öffnen.

**Mit deinen eigenen Büchern:** Installiere das Programm und klicke auf „Mit meiner KI verbinden“. Dort steht die fertige Einstellung, zum Beispiel für LM Studio oder Claude Desktop.

Auch Sprachmodelle machen Fehler, vergleiche deshalb mit dem Original. Bei einem Cloud-Modell gehen deine Frage und die gefundenen Stellen an den Anbieter.

[So verbindest du deine KI](docs/ANLEITUNG.de.md#schritt-2-mit-deinem-ki-assistenten-verbinden) · [Was wir mit verschiedenen Modellen beobachtet haben](docs/ANLEITUNG.de.md#lokal-oder-cloud)

## Für Entwickler

| | |
|---|---|
| **Daten** | [Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2) und [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2) auf Hugging Face: Texte, Vektoren, Indexe |
| **Suchprogramm** | [`skill/shamela-search`](skill/shamela-search): Browserseite, MCP-Anschluss und Skill für KI-Assistenten |
| **Aufbau** | [Wie die Datenbank gebaut ist](docs/AUFBAU.de.md): Entscheidungen, Hardware, Ablauf, Ordner |
| **Messungen** | [Wie wir gemessen haben](METHODS.de.md), mit Grenzen und Fehlern |
| **Eigenes Programm** | [Weg 5 der Anleitung](docs/ANLEITUNG.de.md#weg-5-eigenes-programm) |

> [!IMPORTANT]
> Die Suche nach Bedeutung funktioniert nur mit genau diesem Suchmodell: [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16) (2,2 GB). Mit einem anderen kommt keine Fehlermeldung, sondern nur unsinnige Treffer. Vor jede Frage gehört `query: `. Unser Programm lädt das Modell von selbst.

## Mitmachen

Die Hauptarbeit dieses Projekts sind die **Datenbanken**: die Bücher, fertig umgerechnet in durchsuchbare Vektoren. Damit niemand erst auf einen Entwickler warten muss, geben wir gleich ein Programm dazu, das sofort funktioniert. Es ist **ein Beispiel und nicht das letzte Wort**, und jeder darf es für alle besser machen.

- **Etwas klappt nicht, oder du hast eine Idee?** [Schreib uns auf GitHub](https://github.com/maktabati-ai/maktabati-rag/issues). Dafür musst du nicht programmieren können.
- **Du kannst Python oder HTML?** Ändere die Dateien in [`skill/shamela-search`](skill/shamela-search) und schick uns einen Pull Request. Die Suchseite ist eine einzige Datei, [`page.html`](skill/shamela-search/scripts/page.html), die Suche selbst steht in [`kern.py`](skill/shamela-search/scripts/kern.py). [Worauf es ankommt](CONTRIBUTING.md) (Englisch)
- **Du baust lieber dein eigenes Programm?** Sehr gern. Die Datenbanken liegen auf Hugging Face ([Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2), [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2)), und [Weg 5 der Anleitung](docs/ANLEITUNG.de.md#weg-5-eigenes-programm) zeigt den Anfang. Frei für nicht kommerzielle Nutzung.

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
