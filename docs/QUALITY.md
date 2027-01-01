# Search quality and coverage

[← Back to the start page](../README.md)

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
