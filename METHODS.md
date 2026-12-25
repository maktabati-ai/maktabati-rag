# How we measured, and how you can check it

[Deutsche Fassung](METHODS.de.md)

We want anyone to be able to follow our decisions and find our mistakes. This page explains the tests, their limits and what went wrong. Raw output is in [results/](results), the questions are in [questions/](questions), the scripts are in [tests/](tests).

## How the questions were made

A local language model (Glimmer 1.5 30B) read passages from the books and wrote questions about them. The passage a question came from counts as the correct answer. The questions were **not** written or checked by scholars.

"First hit" means the correct passage was ranked first. "Found within 2,000 tokens" means the evidence appears in the first 2,000 tokens of the results.

## Results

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

## Limits

- All tests used small parts of the library. In the full database there are many more similar passages, so the numbers will probably be lower. **We will measure again on the finished database and publish those numbers.**
- The questions come from a language model and are often close to the source text. Real questions can be harder.
- A different passage may also answer a question correctly, but it counts as a miss.
- The rules for hadith books were chosen and tested on Shamela only.

## Mistakes we found and fixed

- **Wrong page order.** In 1,664 books the source file mixes up its pages. We noticed this only after several tests. The model comparison used version 1 passages. The version 1 against version 2 test, the length tests and the first 512/320 comparison ran before the fix. The hadith test was repeated after it.
- **Unfair first length test.** Its questions came from the old passages, so we repeated the comparison with new questions.
- **Random chapter label.** When two chapters had equally long text in one passage, the label was chosen at random. Now the first one is used.
- **Wrong language labels.** Some Arabic passages are marked as Persian or Ottoman. To be corrected after the run.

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
