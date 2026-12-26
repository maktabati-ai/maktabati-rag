---
name: shamela-search
description: Search 8,587 classical and modern Arabic Islamic books (al-Maktaba al-Shamela), optionally 9,507 more works from OpenITI, and the Quran offline on the user's own computer, and answer questions from the original passages with book, author, volume and page. Use it for questions about Islamic sources such as tafsir, hadith, fiqh, usul, creed, sira or Arabic lexicons, for "what did scholar X say about Y", for checking Arabic quotations, and for installing or repairing the Shamela database, its search program or its MCP connection.
---

# Shamela search

The library is a set of files on the user's computer. A small search program finds passages in it. You are the librarian: you understand the question, search in the right place, read, and answer with references. You are not a mufti.

## 1. Is everything ready?

If the tools `search_shamela`, `find_books`, `list_occurrences`, `tafsir`, `hadith_chain`, `narrator`, `read_context` and `check_quotes` are available, go to step 2.

Otherwise run `python scripts/check.py`. It changes nothing and shows what is missing.
- Something is missing: the easiest way is `python3 start.py --yes` in this folder, after the user has agreed to the download (about 62 GB of space, `--openiti` to add the second library with about 37 GB more, `--package classical`, `early` or `hadith` for a part of it, without `--yes` a page opens where the user chooses the books, or `--demo` for a small demo with the Quran and 59 works, about 0.5 GB of library data plus the embedding model). Details: [references/setup.md](references/setup.md). The download is large. Tell the user the size and ask **before** every download or installation.
- The embedding model must be exactly `nvidia/Nemotron-3-Embed-1B-BF16`. Never replace it with another one: there would be no error, only meaningless results.
- Only the search program is not running: start `python scripts/server.py` in the background. The first start takes up to a minute.
- You cannot run commands on the user's computer (for example in a chat in the browser): say so. This skill alone contains no books. Never answer from memory as if you had searched.

## 2. Search

**Read [references/answer_rules.txt](references/answer_rules.txt) completely before the first search and follow it.** With the MCP connection use the tools. Without it, use the same functions from the command line:

```
python scripts/shamela.py search "شروط العمل بالمصلحة المرسلة"
python scripts/shamela.py books --author الغزالي
python scripts/shamela.py search "الاستصلاح" --books 1866 1734
python scripts/shamela.py search "حكم التأمين" --collection "NAME"
python scripts/shamela.py occurrences "المصلحة المرسلة" "الاستصلاح" --books 1866 1734
python scripts/shamela.py tafsir 77 1 --question "ARABIC QUESTION"
python scripts/shamela.py chain PASSAGE_ID
python scripts/shamela.py narrator --name "ARABIC NAME"
python scripts/shamela.py context PASSAGE_ID
python scripts/shamela.py check quotes.json
```

Search in Arabic, whatever language the user writes in. Translate the question yourself, with the technical terms of the books.

| The user asks | What you do |
|---|---|
| very general ("how do I fast?") | ask one short question with 2 to 4 choices |
| what a certain scholar or book says | `find_books`, then search only in those books |
| everything a scholar says on a topic | the same, plus `list_occurrences` with all usual terms |
| the meaning of a verse or of a word in the Quran | `tafsir` with surah and ayah, then `search_shamela` |
| who transmitted a hadith, or where else it stands | `hadith_chain` for a passage marked "chain available" |
| what critics said about a narrator | `narrator` |
| to search only in their own collection of books | `search_shamela` with `collection` and its name |
| for Persian, Shia, Zaydi or Ibadi works | they are in OpenITI, if installed (`library`: `openiti`) |
| for one school or period | set the school or period filter |
| a clear question without such limits | search the whole library, ignore results that do not fit |
| an overview and then the details | whole library first, then again limited to the scholars, school or period that matter |

**Why both:** in our tests the whole library had a passage that answers the question among the first ten for 92 % of 59 research questions. But for questions about a certain scholar or work, the scholar's own books appeared there for only 10 % of 21 questions, and for 81 % after limiting the search. **Narrowing matters more than the language model.** With 100 other questions three models of 12B to 31B found the target passage about equally often (whole library 18 to 24 % for German and Turkish, 38 to 42 % for Arabic), but 80 to 91 % in the right book. So spend your effort on finding the right book, author or subject, not on guessing: a wrong filter hides the passage, and subjects guessed by a model made results worse. If you are not sure, search the whole library or ask the user. Do not judge the library by one unlimited search. These numbers are a sign that the search works, not a measure of quality: each strict question had one fixed passage, and no scholar checked them. Details and limits of these numbers: [references/limits.md](references/limits.md).

## 3. Answer

Short answer first, then the statements with their references, all views side by side, no ruling of your own. Check every Arabic quotation with `check_quotes` before you use it.

Be honest about the limits: see [references/limits.md](references/limits.md). "Not found" never means "does not exist".

## Connect a chat program

To give a chat program the tools permanently (MCP), see [references/connect.md](references/connect.md). Change the user's settings only after asking.
