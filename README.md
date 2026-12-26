# maktabati-rag

How the vector databases of [maktabati.ai](https://maktabati.ai) are built (version 2, December 2026).

[Deutsche Fassung](README.de.md)

**Goal:** an open, non-commercial library of Islamic texts that anyone can search offline on their own computer. صدقة جارية

**Status, 26 December 2026:** Both libraries are finished and checked: Shamela (8,587 books, 11,773,526 entries, computed in 13.5 hours on two AMD R9700 cards) and OpenITI (9,507 works, 7,852,978 entries, 9 hours 14 minutes). The search program can search both together. Search program and AI skill are a first version, tested on one Linux computer and, with the demo and small choices of books, on one mini PC with Windows 11. How everything was tested, including limits and mistakes: **[METHODS.md](METHODS.md)**.

> **Chat in your own language, with the original sources.** Connect the library to a language model on your computer, through MCP or the skill. Then you ask in your language, the model searches the books, reads the original passages it finds and explains in your language what they say, with book and page. It is like handing a language model an Arabic book and asking what it says about your question.
>
> **The library itself does not translate.** It is a search in the sources and shows the original texts in the original language, mostly Arabic, some Persian. Only the language model translates and explains, and only the passages found. It is not meant for translating whole books. A language model can make mistakes, so always compare with the original.

> ## ⚠️ You need exactly this embedding model
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Without it, search by meaning does not work.** All books were converted into numbers (vectors) with this model, and your question must be converted with the same one. With any other embedding model you get no error message, only **meaningless results**. It is a separate download of 2.2 GB and is not part of this data set. Put `query: ` in front of every question.
>
> Do not confuse it with the *language model* that writes answers. That one is optional and you can choose it freely.

## Search quality in short: read this before you judge it

**Downloading the database is only the first step.** How good the results are also depends on how you search and which language model you use.

**How to read these numbers.** They are a sign that the basic search works reliably. They are **not** an absolute measure of quality. In the strict tests a passage was picked first and a question was then written for it. Only that passage counts, even if another one answers the question better. Real quality can only be judged by people who ask their own questions and know the sources.

**1. Finding one particular passage (strict test).** Share of questions whose target passage was among the first ten results (Recall@10). 348 questions to Shamela, 360 to Arabic works in OpenITI, asked in Arabic, search by meaning plus keywords:

| Where you search | Shamela | OpenITI |
|---|---|---|
| Whole library | 51 % | 51 % |
| Correct period | 66 % | 66 % |
| Correct subject | 69 % | 67 % |
| Correct subject and period | 80 % | 76 % |
| Books of the right author | 89 % | 87 % |
| The right book | 90 % | 89 % |

**2. Answering a research question (Shamela, 59 questions).** Here every fitting passage counts. Share of questions with at least one passage in the first ten that answers them:

| | Whole library | Correctly narrowed |
|---|---|---|
| Any book answers the question | 92 % | 93 % |
| The answer comes from the source asked for, such as that school of law, period or scholar | 53 % | 93 % |
| Only the 21 questions about a certain scholar or work: in his own books | 10 % | 81 % |

**3. Does the language model matter? (Shamela, 100 new questions, strict test)** The questions are shorter and more general than in test 1, so the numbers are lower. Target passage among the first ten:

| Question in | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | No language model | In the right book, all three models |
|---|---|---|---|---|---|
| German | 19 % | 21 % | 18 % | 22 % | 80–87 % |
| Turkish | 19 % | 24 % | 20 % | **4 %** | 84–90 % |
| Arabic | 41 % | 42 % | 38 % | 42 % | 91 % |

The three models were close together, and none of these differences between them is certain. Turkish questions must be translated into Arabic first.

**What this means:** Narrowing the search to the right book, author or subject helps far more than changing the language model. Search the whole library for an overview, then narrow it to read a certain scholar, school of law, period or book. A wrong filter hides the right passage.

**Weak points of these tests:** The filters were always correct, so this is the best case. The questions of test 1 were written by a language model (Glimmer), those of tests 2 and 3 by an AI assistant (Claude), which knew the passage in test 3. Glimmer judged test 2. A second judge, Gemma 4 12B, was more generous (98 % instead of 92 % in the first row). Differences of a few points can be chance. No scholar has checked questions or results. The quality of written answers was not measured.

**Your results will differ.** Expect to adjust the model, prompts and settings to your own computer and your own questions. All questions and results are on [GitHub](https://github.com/maktabati-ai/maktabati-rag/tree/main/results/full_database).

## Think of it as a librarian

You ask a question, and the librarian walks to the shelves and comes back with the pages that fit, each with book, author, volume and page. You do the reading and judging yourself. It is **not an all-knowing machine and does not issue fatwas**. It is a tool for research and for looking things up.

### What is the advantage over having all the books as plain text?

| Books as plain text | This library |
|---|---|
| You find only the exact word you type | It searches by **meaning** and also finds passages in different wording, combined with keyword search |
| You must know the Arabic term | You can ask in your own language, and a language model turns the question into Arabic |
| You open book after book | 8,587 books at once, in seconds. With OpenITI another 9,507 works |
| You must work out where a passage comes from | Every result has author, year of death, volume and page, where the source gives them |
| Hard to narrow down | Filter by subject, school of law, period, author, single book or your own collection of books |
| Too large for an AI assistant to read | The assistant receives only the fitting passages and can answer with references instead of from memory |

Plain text is still better for reading a whole book from beginning to end. For that, open the book itself.

## Get started

**Install on Windows:** download `Maktabati-Setup.exe` from the [latest release](https://github.com/maktabati-ai/maktabati-rag/releases/latest) and double-click it. Python is already inside. **On Linux and Mac:** download `shamela-search.zip` there, unpack it and start `bash start-linux.sh` or double-click `start-mac.command`. A page opens where you choose your books. The program does the rest. The second library, OpenITI, is on the same page.

**Prefer to search with your own AI?** You do not need our interface. The program downloads the books, and with the button “Connect my AI” your AI uses exactly these books, for example in LM Studio or Claude Desktop. No second download. [How it works](docs/GUIDE.md#step-2-connect-your-ai-assistant)

**The library supplies the passages, the interpretation comes from the language model.** In our small comparison two AI programs found largely the same passages, but did not explain them equally well. [What we saw](docs/GUIDE.md#local-or-cloud)

**Choose your books by clicking.** You do not need everything: choose from Shamela, OpenITI or both. Take the classical heritage up to 1300 AH, the early works up to 600 AH, only hadith and tafsir, or tick single books in the list. The size is shown before you start. [More about it](docs/GUIDE.md#choose-your-books-by-clicking)

![The page for choosing books: ready-made collections on top, the list of books below](docs/choose-books.jpg)

**Short on space?** `python3 start.py --demo` starts with the Quran and 59 well-known works, including five tafsirs: about 0.5 GB of library data plus 2.2 GB for the embedding model and the Python packages. The local **MCP server** is included, so your own assistant can use it. [How it works](docs/GUIDE.md#short-on-space-start-with-the-demo-library)

The [online demo](https://huggingface.co/spaces/Maktabati/shamela-search) is only an example on a free server without a language model. The data and the program are open, so you can build your own page or app (non-commercial).

**[Step-by-step guide](docs/GUIDE.md)**: install, search well, and connect a local or cloud AI assistant (web page, MCP, skill).

Everything runs offline at home, without a cloud service. The menu of the web page comes in English, Arabic, Turkish and German.

## Take part

The main work of this project is the **databases**: the books, already turned into searchable vectors. So that nobody has to wait for a developer before using them, we add a program that works right away. It is **an example, not the final word**, and everyone is welcome to make it better for all.

- **Something does not work, or you have an idea?** [Open an issue](https://github.com/maktabati-ai/maktabati-rag/issues). You do not need to be a programmer.
- **You can write Python or HTML?** Change the files in [`skill/shamela-search`](skill/shamela-search) and send a pull request. The search page is one file, [`page.html`](skill/shamela-search/scripts/page.html), the search itself is [`kern.py`](skill/shamela-search/scripts/kern.py). [What to watch for](CONTRIBUTING.md)
- **You would rather build your own program?** Please do. The databases are on Hugging Face ([Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2), [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2)), and [way 5 of the guide](docs/GUIDE.md#way-5-your-own-program) shows how to begin. Free for non-commercial use.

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

## What the collection covers, and what is missing

Shamela is a selection, and the selection shapes what a search finds. We counted the 8,587 books:

| | Books |
|---|---|
| Hadith collections | 1,241 |
| Creed (*aqida*) | 807 |
| Fiqh: Hanbali / Shafi'i / Maliki / Hanafi | 153 / 90 / 89 / 87 |
| Authors with the most titles: al-Mu'allimi / al-Suyuti / Ibn Uthaymin / Ibn Taymiyya | 131 / 108 / 108 / 100 |

We also looked for about 120 well-known authors. We found **no book of their own** by, for example:

- Twelver Shia: al-Kulayni, al-Shaykh al-Mufid, al-Majlisi
- Ibadi: Atfayyish, Nur al-Din al-Salimi
- Sufi: Ibn Arabi, al-Sha'rani, Ibn Ata Allah
- Modern: Sayyid Qutb, Hasan al-Banna, al-Qaradawi, Taqi al-Din al-Nabhani

Some of them appear only in books about them or against them. The list of names is our own choice, and different spellings may have been missed. This is a count, not a judgement of any author or school.

### The second library: OpenITI

[Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2) holds 9,507 works from [OpenITI](https://openiti.org). About 2,189 of them are also in Shamela. It adds 690 Persian works, Shia, Zaydi and Ibadi collections, Ibn Arabi, al-Sha'rani and Sayyid Qutb's *Fi Zilal al-Quran*. Gaps remain: we did not find al-Banna, al-Qaradawi or Taqi al-Din al-Nabhani in it.

**Does searching both help?** We asked 760 identical questions about passages from both libraries, with keyword search. The passage we were looking for was in the top 10:

| Question in | Shamela only | OpenITI only | Both |
|---|---|---|---|
| Arabic | 31 % | 36 % | 41 % |
| German | 19 % | 23 % | 24 % |

In German the lead over OpenITI alone is too small to be certain. If you know which library a book is in, search only there: passages from Shamela were found in 40 % of cases in Shamela alone and in 36 % in both together, passages from OpenITI in 52 % and 46 %. These questions were harder than those above, so do not compare the two tables.

**Subjects in OpenITI:** many works have none in the source. We filled the gaps and marked every one: **S** = taken from the same book in Shamela (3,930 works), **\*** = guessed by a language model (2,935 works, about one in four is wrong), **✎** = chosen by you. 812 works still have none.

## Use it

[`skill/shamela-search/`](skill/shamela-search) contains the search program with a web page, a connection for chat programs (MCP) and instructions that an AI assistant can read by itself. It can also look up a verse in five tafsirs, limit the search to single books or to **your own collections**, and show chains of narrators with parallel hadiths for ten editions in Shamela and eight in OpenITI. You can sort OpenITI works without a subject yourself. Tested on one Linux computer and, with the demo and small choices of books, on one mini PC with Windows 11.

The data (texts, vectors, indexes) is on Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) and [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2). Guide for users: [docs/GUIDE.md](docs/GUIDE.md).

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

**Rights holders:** The texts come from al-Maktaba al-Shamela. Rights in the books remain with their owners. If you hold rights in a book and do not want it here, please tell us in the [Community tab](https://huggingface.co/datasets/Maktabati/shamela-v2/discussions) of the data set on Hugging Face and we will remove it.

**A request:** please never alter the wording of the Quran.
