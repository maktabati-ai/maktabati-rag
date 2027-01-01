# How the databases are built

[← Back to the start page](../README.md)

**Status, 26 December 2026:** Both libraries are finished and checked: Shamela (8,587 books, 11,773,526 entries, computed in 13.5 hours on two AMD R9700 cards) and OpenITI (9,507 works, 7,852,978 entries, 9 hours 14 minutes). The search program can search both together. Search program and AI skill are a first version, tested on one Linux computer and, with the demo and small choices of books, on one mini PC with Windows 11. How everything was tested, including limits and mistakes: **[METHODS.md](../METHODS.md)**.

> ## ⚠️ You need exactly this embedding model
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Without it, search by meaning does not work.** All books were converted into numbers (vectors) with this model, and your question must be converted with the same one. With any other embedding model you get no error message, only **meaningless results**. It is a separate download of 2.2 GB and is not part of this data set. Put `query: ` in front of every question.
>
> Do not confuse it with the *language model* that writes answers. That one is optional and you can choose it freely.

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
| Shamela and OpenITI | Separate databases, one search | Users can choose one or search both |
| Packages | 2048 dimensions int8 (standard), 1024 int8 (small) | Standard has no measurable loss |

OpenITI follows the same rules: one entry per hadith in 1,150 works, and one entry per person in 235 biographical works.

## Use it

[`skill/shamela-search/`](../skill/shamela-search) contains the search program with a web page, a connection for chat programs (MCP) and instructions that an AI assistant can read by itself. It can also look up a verse in five tafsirs, limit the search to single books or to **your own collections**, and show chains of narrators with parallel hadiths for ten editions in Shamela and eight in OpenITI. You can sort OpenITI works without a subject yourself. Tested on one Linux computer and, with the demo and small choices of books, on one mini PC with Windows 11.

The data (texts, vectors, indexes) is on Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) and [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2). Guide for users: [docs/GUIDE.md](GUIDE.md).

## Hardware

One home computer, no cloud: 2 × AMD Radeon AI PRO R9700 (32 GB each), AMD Ryzen 9 9950X, 128 GB memory, Ubuntu 26.04, PyTorch 2.14 with ROCm 7.2.

| Step | Time |
|---|---|
| 11,773,526 vectors, both cards | 13.5 hours |
| Fast index (HNSW), 30 threads | 33 minutes |
| Keyword index | 20 minutes |

Searching needs no graphics card: 2 to 6 seconds per search on this computer. Weaker computers have not been tested.

## Known pitfalls

- **Page order:** always sort `pages.jsonl` by `shamela_page_id`. In file order, 1,664 books are scrambled.
- **IDs:** in version 1, identical IDs overwrote each other and about 850,000 entries were lost. IDs are now checked for duplicates before anything is computed.
- **Search index (HNSW):** build it at the very end.
- **Questions in Turkish:** have a language model translate them into Arabic first.
- **Empty books:** 6156 and 269 have no text in the source.

## How to run

```bash
bash programm/lauf.sh TARGET_FOLDER        # everything
bash programm/lauf.sh TARGET_FOLDER 60     # trial with 60 books
```

1. `lauf_zerlegen.py` splits the books and the Quran into entries (CPU)
2. `lauf_rechnen.py` computes the vectors, one process per GPU, 8 entries at a time
3. `lauf_pruefen.py` verifies every file

Afterwards, in this order: `int8_packen.py` and `int8_umpacken.py` (small vectors), `stichwort_bauen.py` (keyword index), `hnsw_bauen.py` (fast index).

After an interruption, run the same command again. Finished parts are kept.

The scripts expect fixed folders: themselves in `~/rag/v2`, the Python environment in `~/rag/venv`, and the sources in `~/rag/shamela_quelle` and `~/rag/koran_medina`. Adjust the paths for other machines.

## Folders

- `programm/`: everything needed for the build. The splitting rules are in `text.py`.
- `tests/`: the experiments behind the decisions. These are working files and not tidied up.
- `questions/`: the test questions
- `results/`: raw results. `results/full_database/` holds those for the complete library
- `docs/`: guide for users in English and German
- `skill/`: search program, chat connection and instructions for AI assistants

File names, code comments and raw results are still partly in German. Texts and vectors are not stored here because they are too large.
