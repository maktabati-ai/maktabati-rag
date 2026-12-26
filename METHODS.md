# How we measured, and how you can check it

[Deutsche Fassung](METHODS.de.md)

We want anyone to be able to follow our decisions and find our mistakes. This page explains the tests, their limits and what went wrong. Raw output is in [results/](results), the questions are in [questions/](questions), the scripts are in [tests/](tests).

## How the questions were made

A local language model (Glimmer 1.5 30B) read passages from the books and wrote questions about them. The passage a question came from counts as the correct answer. The questions were **not** written or checked by scholars.

"First hit" means the correct passage was ranked first. "Found within 2,000 tokens" means the evidence appears in the first 2,000 tokens of the results.

## Results of the small tests

These tests decided how the database was built.

**Embedding model.** 348 questions, 38,479 passages, uncertainty about ±5 points, first hit:

| Model | Arabic | German | English | Persian | Turkish |
|---|---|---|---|---|---|
| Nemotron-3-Embed-1B | **81.6 %** | **73.3 %** | **71.3 %** | **72.4 %** | 19.0 % |
| bge-m3 | 73.9 % | 43.4 % | 38.5 % | 61.2 % | 37.9 % |
| arctic-l-v2 | 72.1 % | 45.7 % | 43.7 % | 62.4 % | **41.1 %** |
| Keyword search only | 71.6 % | not tested | not tested | not tested | not tested |

For Arabic combined with keyword search, the gap is small: Nemotron 82.8 %, e5-large 81.0 %. The clear advantage is in questions asked in other languages.

**Version 1 against version 2.** 348 questions, same pages from 284 books, meaning-based search only, first hit. Version 2 is shown without book and chapter in the search text, as it is built now:

| Question in | Version 1 | Version 2 |
|---|---|---|
| Arabic | 32.2 % | 59.8 % |
| German | 2.9 % | 48.3 % |
| English | 2.3 % | 48.6 % |
| Persian | 16.4 % | 48.0 % |
| Turkish | 2.0 % | 11.8 % |

**Passage length.** 714 questions from random places in the original texts, Arabic with keyword search, found within 1,000 / 2,000 / 4,000 tokens: old rule (512 tokens, 50 overlap) 77.2 / 84.2 / 89.6 %, new rule (about 320) 81.5 / 87.1 / 92.3 %. The new rule was ahead in all twelve measurements, but only five of the twelve differences are statistically clear or borderline. In an earlier test with 340 questions, 200, 320 and the old rule could not be told apart. That test used questions taken from the old passages.

**One hadith = one entry.** 485 questions, 40 hadith books, Arabic with keyword search, found within 2,000 tokens: 69.5 % with normal passages, 78.8 % with the hadith rule. All twelve differences are statistically clear.

**Smaller vectors.** 2048 dimensions in int8 showed no measurable loss against 16 bit. With 1024 dimensions in int8, correct passages in the top 10 dropped by 1.4 points (Arabic) to 4.6 points (English).

**Turkish.** Asked directly, 12.4 % first hits. Translated into Arabic first, 44.5 %.

## Results on the complete database

Measured on 25 December 2026 with all 11,773,526 entries. **These are the numbers that matter.** They are much lower than in the small tests above, because the whole library contains many similar passages.

**How we counted.** For each question one passage is known in advance. "First" and "top 10" say how often this wording was found there, in whichever edition. Another good passage on the same topic counts as a miss. So 51 % does **not** mean that only 51 % of the answers are right. With 348 questions, differences of a few points can be chance.

**Search in the whole library** (348 questions, fast index, first / top 10):

| Question in | Large version (2048) | Small version (1024) |
|---|---|---|
| Arabic | 23 / 49 % | 23 / 48 % |
| Arabic, plus keyword search | 27 / 51 % | 28 / 52 % |
| German | 16 / 36 % | 15 / 33 % |
| English | 16 / 34 % | 15 / 31 % |
| Persian | 17 / 35 % | 18 / 31 % |
| Turkish | 2 / 4 % | 1 / 3 % |
| Turkish, translated into Arabic | 16 / 35 % | 16 / 35 % |

The small version is enough if questions are asked in Arabic or translated into it.

**Compression costs almost nothing.** Exact search, Arabic: 24 / 49 % with the 16-bit original, 24 / 49 % with 2048 int8, 24 / 48 % with 1024 int8. The fast index (HNSW) finds 97.4 % of the top 10 of the exact 1024 search.

**Searching in the right place helps most.** Here we told the program the correct area, so this is the best case (large vectors, exact search, first / top 10):

| Question in | Whole library | Correct subject group (8 groups) | Correct category (40 categories) |
|---|---|---|---|
| Arabic, plus keyword search | 27 / 52 % | 30 / 61 % | 35 / 69 % |
| German | 17 / 37 % | 21 / 45 % | 25 / 50 % |
| English | 17 / 36 % | 21 / 43 % | 24 / 50 % |
| Persian | 18 / 37 % | 22 / 46 % | 25 / 53 % |

**Narrowing in every way the program offers (26 December 2026).** Same strict test with the search program itself, correct filter given, Arabic questions, first / top 10. This run also covers OpenITI:

| Where we searched | Shamela, meaning + keywords | Shamela, meaning only | Shamela, German question | OpenITI, meaning + keywords |
|---|---|---|---|---|
| Whole library | 27 / 51 % | 23 / 49 % | 16 / 36 % | 24 / 51 % |
| Period | 36 / 66 % | 33 / 61 % | 23 / 50 % | 32 / 66 % |
| Subject | 35 / 69 % | 33 / 62 % | 25 / 50 % | 33 / 67 % |
| Subject and period | 47 / 80 % | 41 / 75 % | 31 / 64 % | 42 / 76 % |
| Author's books | 60 / 89 % | 56 / 85 % | 46 / 78 % | 62 / 87 % |
| The book | 68 / 90 % | 63 / 88 % | 55 / 82 % | 65 / 89 % |

348 questions for Shamela, 360 for Arabic works in OpenITI (11 of these questions concern books without a subject and count as misses there). For Persian works (57 questions, nearly all poetry) the top 10 rose from 40 to 61 % in the right book.

**Research questions instead of one fixed passage (26 December 2026).** 59 questions as a reader would ask them: 16 on a school of law, 13 on a scholar, 8 on a period, 14 on a subject, 8 on a single work. Questions and filters were written by an AI assistant (Claude) before the search and not changed afterwards. Glimmer graded every passage without seeing how it was found: 2 = answers the question, 1 = same topic, 0 = does not fit. Claude graded 40 of them separately first; on "answers or not" both agreed in 37. Share of questions with an answering passage, Arabic, meaning plus keywords, first / top 3 / top 10:

| | Whole library | Narrowed |
|---|---|---|
| From any book | 59 / 86 / 92 % | 63 / 85 / 93 % |
| From the source asked for | 10 / 31 / 53 % | 63 / 85 / 93 % |
| 21 questions on a scholar or work, from his own books | 0 / 0 / 10 % | 43 / 62 / 81 % |

So for an overview narrowing brought no measurable gain. The gain is in reading the source itself. We added the second row after seeing the first result, because a modern book reporting a scholar's view is not the scholar's own text. Search by meaning alone put an answer first more often (78 instead of 59 % in the whole library); in the strict test keywords helped. The questions cover mostly well-known topics, the judge is a language model, and 59 questions are few.

**But guessing the area does harm.** A local language model (Glimmer 1.5 30B) translated the question and chose the subject groups by itself. The right group was missing in 20 to 24 % of the questions. 174 questions, large vectors, first / top 10:

| Way of searching | Arabic | German | Turkish |
|---|---|---|---|
| Question as asked | 22 / 49 % | 17 / 40 % | 2 / 5 % |
| Translated into Arabic | 22 / 50 % | 17 / 43 % | 17 / 38 % |
| **Translated, plus keyword search** | **25 / 53 %** | **19 / 45 %** | **15 / 40 %** |
| ... only in the groups chosen by the model | 20 / 46 % | 15 / 37 % | 12 / 33 % |
| ... plus two or three extra queries | 12 / 38 % | 10 / 30 % | 8 / 26 % |

**Leaving out areas that do not fit.** 174 questions each: leaving out only language, literature and poetry, unless the model names them, changed nothing measurable (Arabic 25 / 54 %, German 19 / 45 %). Leaving out history and general works as well made it worse (22 / 50 % and 16 / 40 %).

Giving the chosen groups only a small bonus instead of a hard filter brought no gain either. A bonus for early works also brought no clear gain. It is a matter of taste and can be switched off.

**A named scholar: search in his own books.** One example, not a statistic: in three books by al-Ghazali (d. 505 AH), 31 passages contain the technical term for *al-masalih al-mursala*. Six searches in the whole library showed none of them, the same six limited to these books found 18, and a plain list of all occurrences found all 31.

**Keyword search.** We leave out words that occur in more than 5 % of all entries. This costs about one point (27 / 52 instead of 28 / 53 %) but takes 2 to 3 instead of 15 to 17 seconds with 20 searches at once.

**Length and hadith tests repeated.** Evidence within the first 2,000 tokens, Arabic with keyword search: 44 % for the 714 questions from random passages, 38 % for the 485 hadith questions. With the correct category: 58 % and 48 %.

**Quotations by the language model.** In one of our trials 2 of 5 Arabic quotations did not stand like that in the source. We therefore added a tool that compares every quotation with the text. In the next trial all 6 were literal. These are single trials, and only the wording is checked.

**Does the language model matter? (26 December 2026)** It translates the question and picks search terms. We compared three models in two strict tests on the whole library, meaning plus keywords. For the second test an AI assistant (Claude) wrote 100 new questions, each in three languages, for randomly drawn passages, at most one per book. 125 were drawn, 25 were left out because they were only indexes, footnotes, manuscript lists or word-by-word grammar. All questions were fixed before the search. First / top 10:

| | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | No language model |
|---|---|---|---|---|
| Test A, 174 questions, German | 18 / 44 % | 17 / 39 % | 13 / 34 % | |
| Test A, Turkish | 14 / 40 % | 16 / 39 % | 12 / 35 % | |
| Test A, Arabic | 26 / 52 % | 25 / 53 % | 23 / 48 % | |
| Test B, 100 questions, German | 6 / 19 % | 9 / 21 % | 5 / 18 % | 6 / 22 % |
| Test B, Turkish | 7 / 19 % | 8 / 24 % | 7 / 20 % | 2 / 4 % |
| Test B, Arabic | 17 / 41 % | 18 / 42 % | 16 / 38 % | 18 / 42 % |

Test A was not quite fair: Glimmer had written these questions and was allowed to reason first, the Gemma models were not. Its values differ by a point from the older table above because we ran it again. In test B no model reasoned. Glimmer with reasoning found 23 / 22 / 43 % (German / Turkish / Arabic) in the top 10 there, instead of 19 / 19 / 41 %. In test A only the gap between Glimmer and Gemma 4 12B in German was clear (10 points, 95 % range 3 to 17). In test B no difference between the models was certain.

**Narrowing made a far larger difference.** Test B again, now searching only in the right place, meaning only, top 10:

| Question in | Where | Glimmer 1.5 30B | Gemma 4 31B | Gemma 4 12B | No language model |
|---|---|---|---|---|---|
| German | right subject | 36 % | 41 % | 37 % | 31 % |
| German | right book | 87 % | 85 % | 80 % | 80 % |
| Turkish | right subject | 36 % | 45 % | 39 % | 9 % |
| Turkish | right book | 85 % | 90 % | 84 % | 33 % |
| Arabic | right subject | 54 % | 56 % | 55 % | 56 % |
| Arabic | right book | 91 % | 91 % | 91 % | 91 % |

So the choice among these models mattered little for finding passages, choosing the right place mattered a lot. Turkish needs the translation. We did not test smaller models, and we did not measure how well the models write answers.

**Does this also apply to OpenITI?** We measured the gain from narrowing on the Arabic works in OpenITI itself, and it is almost as large as in Shamela. The research questions and the comparison of language models were done with Shamela only. We expect the same picture for the Arabic works in OpenITI, because the search works the same way, but we have not measured it. This does not apply to the Persian works: they are found less reliably, and we have not tested narrowing there.

**All three models are poor at guessing the subject.** The right subject group was among their choices in 68 to 78 % of test A. Searching only in the groups they chose made results worse for every model and language (for example Glimmer, German: 37 instead of 44 %). Filters should come from you, not from a guess.

**A second judge for the research questions.** Gemma 4 12B graded the same 1,814 passages. It agreed with Glimmer on "answers or not" in 84 %. It was more generous: any book 98 % (Glimmer 92 %) in the whole library, from the source asked for 54 % (53 %) in the whole library and 98 % (93 %) narrowed. The size of the numbers depends on the judge. The gain from narrowing does not.

### Weak points of our method

Please read the numbers as a sign that the basic search works reliably, not as an absolute measure of quality.

- **Selection.** In the strict tests a passage was picked first and the question was written for it. The writer knew the answer, and an answer certainly exists. Real questions are different.
- **Only one passage counts.** Another passage may answer the question better and still counts as a miss. We do not know how often this happens.
- **Filters were always correct.** In real use you may choose the wrong book or subject, and then the right passage is hidden.
- **Language models wrote the questions and judged the research test.** No scholar has checked questions, passages or grades.
- **Few questions.** With 100 questions the uncertainty is up to 10 points, with 59 up to 13.
- **Not measured:** whether the best evidence was found, whether a written answer is correct, how well the search works for real users.

Real quality can only be judged by people who ask their own questions and know the sources. A better test would take a treatise by a recognised scholar, ask its questions and check whether the search finds the evidence the scholar cites. We have not done this. If you do, please tell us the result.

All questions with their target passages, the passages left out, the scripts and the raw results are in [questions/](questions), [tests/full_database/](tests/full_database) and [results/full_database/](results/full_database).

## What we would tell someone who starts now

1. Do not trust tests on a small part of the library. First hits in Arabic fell from 60 % to 23 % on the complete one.
2. Let the language model translate the question into Arabic, and combine meaning with keywords.
3. Limit the search only by what is known for certain: a named scholar, book, school or period. Never let the model guess the area.
4. For "everything scholar X says about Y", list all occurrences in his books in addition to the search.
5. Split questions that ask several things and search for each part.
6. If a question is very general, ask back first.
7. Check every quotation against the text by program.
8. Compress after computing: int8 with 1024 dimensions needs a quarter of the space of 2048 in 16 bit and loses little, above all in Arabic.

## Limits

- The collection is Shamela's selection. Some authors and schools of thought are missing. A majority among the search results is not a majority among scholars.
- The tests that decided the model, the passage length and the hadith rule used small parts of the library. Only the results on the complete database show what to expect.
- The questions come from a language model and are often close to the source text. Real questions can be harder.
- A different passage may also answer a question correctly, but it counts as a miss.
- The rules for hadith books were chosen and tested on Shamela only.

## Mistakes we found and fixed

- **Wrong page order.** In 1,664 books the source file mixes up its pages. We noticed this only after several tests. The model comparison used version 1 passages. The version 1 against version 2 test, the length tests and the first 512/320 comparison ran before the fix. The hadith test was repeated after it.
- **Unfair first length test.** Its questions came from the old passages, so we repeated the comparison with new questions.
- **Random chapter label.** When two chapters had equally long text in one passage, the label was chosen at random. Now the first one is used.
- **Wrong language labels.** Some Arabic passages are marked as Persian or Ottoman. Corrected after the run: 99 labels were changed after looking at each case. Short Persian footnotes may still be labelled as Arabic.

## Checks built into the program

- No ID may occur twice, otherwise the run stops.
- The letters of every book are counted before and after splitting. In the samples we examined, only decorative strokes were missing.
- No passage may exceed 400 tokens.
- The Quran text is compared with a second source on every run. There is one known difference, in 52:37, where a small letter is placed below instead of above. We use the Madinah text.
- After six forced interruptions, a trial with 60 books gave exactly the same 26,029 vectors as an undisturbed run.
- `programm/SHA256SUMS` lists the checksums of the program files used for the Shamela run. A small fix for overlong passages was added during splitting. 500 finished books were compared again and were identical.

## Check it yourself

1. Download the sources named in the README.
2. Install `requirements.txt` and adjust the folder paths.
3. Run the trial with 60 books, then compare a few entries with the printed book by volume and page.

If you find a mistake, please tell us.
