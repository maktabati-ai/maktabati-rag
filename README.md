# maktabati-rag

How the vector databases of [maktabati.ai](https://maktabati.ai) are built (version 2, December 2026).

[Deutsche Fassung](README.de.md)

**Goal:** an open, non-commercial library of Islamic texts that anyone can search offline on their own computer. صدقة جارية

**Status, 25 December 2026:** Shamela is being computed (11,773,526 entries). OpenITI comes next. How everything was tested, including limits and mistakes: **[METHODS.md](METHODS.md)**.

## Main decisions

| Topic | Decision | Reason |
|---|---|---|
| Embedding model | nvidia/Nemotron-3-Embed-1B-BF16 | Best results in our own tests, especially for classical Arabic, German, English and Persian |
| Quran | One ayah = one entry, never split | Text of the King Fahd Complex in Madinah (Hafs); included in every database |
| Hadith collections | One hadith = one entry in 774 clearly numbered books | Found 79 % instead of 70 % of the passages in our test (2,000 tokens, Arabic, with keyword search) |
| Other books | About 320 tokens, 400 at most | Ahead of 512/50 in all twelve measurements, though not every difference is statistically clear |
| Overlap | Only where a sentence had to be cut | Avoids needless repetition |
| Book and chapter | Stored as metadata, not in the search text | Adding them to the search text did not help |
| Footnotes | Separate, labelled entries | Missing in version 1 |
| Shamela and OpenITI | Separate databases | Users can choose |
| Packages | 2048 dimensions int8 (standard), 1024 int8 (small) | Standard has no measurable loss |

The rules for hadiths and passages are only settled for Shamela so far. OpenITI will be decided separately.

## Known pitfalls

- **Page order:** always sort `pages.jsonl` by `shamela_page_id`. In file order, 1,664 books are scrambled.
- **IDs:** in version 1, identical IDs overwrote each other and about 850,000 entries were lost. IDs are now checked for duplicates before anything is computed.
- **Search index (HNSW):** build it at the very end.
- **Questions in Turkish:** have a language model translate them into Arabic first.
- **Empty books:** 6156 and 269 have no text in the source.
- **Language labels:** a few Arabic passages are still wrongly labelled `fa` or `ota` in `passage_language`. This will be corrected after the run.

## How to run

```bash
bash programm/lauf.sh TARGET_FOLDER        # everything
bash programm/lauf.sh TARGET_FOLDER 60     # trial with 60 books
```

1. `lauf_zerlegen.py` splits the books and the Quran into entries (CPU)
2. `lauf_rechnen.py` computes the vectors, one process per GPU, 8 entries at a time
3. `lauf_pruefen.py` verifies every file

After an interruption, run the same command again. Finished parts are kept.

The scripts expect fixed folders: themselves in `~/rag/v2`, the Python environment in `~/rag/venv`, and the sources in `~/rag/shamela_quelle` and `~/rag/koran_medina`. Adjust the paths for other machines.

## Folders

- `programm/`: everything needed for the build. The splitting rules are in `text.py`.
- `tests/`: the experiments behind the decisions. These are working files and not tidied up.
- `questions/`: the test questions
- `results/`: raw results

File names, code comments and raw results are still partly in German. Texts and vectors are not stored here because they are too large.

## Sources

- Shamela: [AuthenticIlm/Shamela4_Full_DB](https://huggingface.co/datasets/AuthenticIlm/Shamela4_Full_DB)
- OpenITI: release 2025.1.9 from Zenodo, CC BY-NC-SA 4.0
- Quran: King Fahd Glorious Quran Printing Complex, Madinah (KFGQPC Hafs)

## Licence

This project is *sadaqah jariyah*: free for everyone to benefit from.

- Use it, share it and build on it, free of charge
- Not for commercial use
- Always name the source: maktabati.ai and the sources listed above
- Clearly mark any changes, and share changed versions under the same terms

Formally: [CC BY-NC-SA 4.0](LICENSE). It covers our own work. Rights in the underlying texts and editions remain with their owners.

**A request:** please never alter the wording of the Quran.
