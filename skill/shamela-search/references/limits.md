# What to expect

**How we measured.** For each of 174 questions we knew one particular passage. We counted how often exactly this wording was among the results. The whole library of 11.8 million entries was searched, with the question translated into Arabic by a local language model, plus keyword search.

| Language of the question | Passage is first | Among the first 10 |
|---|---|---|
| Arabic | 25 % | 53 % |
| German | 19 % | 45 % |
| Turkish | 15 % | 40 % |
| Turkish, not translated | 2 % | 5 % |

**What the numbers do not mean.** 53 % does not mean that 53 % of the answers are right. Many topics are treated in hundreds of books. Another good passage on the same topic counts as a miss here. They do mean that one single search is not enough to be sure.

**With the correct filter** (same kind of strict test, 348 questions in Arabic, search by meaning plus keywords, target passage among the first 10):

| Where you search | Shamela | OpenITI (360 questions) |
|---|---|---|
| Whole library | 51 % | 51 % |
| Correct period | 66 % | 66 % |
| Correct subject | 69 % | 67 % |
| Correct subject and period | 80 % | 76 % |
| Books of the right author | 89 % | 87 % |
| The right book | 90 % | 89 % |

**Research questions** (59, Shamela, at least one of the first 10 passages answers the question): 92 % in the whole library, 93 % narrowed. From the source asked for, such as that school or scholar: 53 % and 93 %. The 21 questions about a scholar or work, from his own books: 10 % and 81 %. The questions were written by an AI assistant (Claude) and cover mostly well-known topics, a local language model (Glimmer) judged the passages, and no scholar has checked them.

**Which language model?** 100 new questions written by an AI assistant (Claude) for randomly drawn passages, target passage among the first 10:

| Question in | Whole library, three models | Whole library, no model | Right book, three models | Right book, no model |
|---|---|---|---|---|
| German | 18 to 21 % | 22 % | 80 to 87 % | 80 % |
| Turkish | 19 to 24 % | 4 % | 84 to 90 % | 33 % |
| Arabic | 38 to 42 % | 42 % | 91 % | 91 % |

The models were Muse Glimmer 1.5 30B, Gemma 4 31B and Gemma 4 12B. No difference between them was certain here. Narrowing to the right place helped far more than changing the model. Turkish must be translated into Arabic first. Smaller models and the quality of written answers were not tested.

**Weak points of these tests.** Read the numbers as a sign that the basic search works reliably, not as an absolute measure.
- A passage was picked first and the question was written for it. Real questions are different.
- Only that passage counts, although another one may answer the question better.
- Filters were always correct. A wrong filter hides the right passage.
- Language models wrote the questions and judged the research questions. A second judge (Gemma 4 12B) gave 98 instead of 92 %. No scholar has checked anything.
- With 100 questions the uncertainty is up to 10 points, with 59 up to 13.

Only people who ask their own questions and know the sources can judge the real quality.

**What helps**
- Naming the scholar or book. In one example ("al-Masalih al-Mursala", three books by al-Ghazali) six searches in the whole library found none of the 31 passages that use the term, six searches limited to his books found 18, and `list_occurrences` found all 31. This is a single example.
- A known, correct category. A guessed one makes results worse: the right subject was missing in about one of five questions.
- The language model's translation into good Arabic technical terms. Results depend on it.

- For a verse: the fixed list of tafsirs. A short question ("What does al-Mursalat mean?") put al-Tabari on rank 27, because his text is spread over many passages that start with chains of narrators. The program therefore looks the verse up directly in the works listed in `scripts/tafsirs.json` (al-Tabari, al-Baghawi, al-Razi, al-Qurtubi, Ibn Kathir). The place is found by aligning the Quran text with the whole book. Before the headings of the editions were used, this agreed with those headings for 98.5 % of 6,235 verses in al-Razi and 99.0 % of 6,227 in al-Qurtubi (tolerance: a few passages). For al-Tabari it was compared with the verse references in the metadata of the source: 98.6 % of 6,235 verses exact, 99.3 % within two pages. Al-Baghawi and Ibn Kathir were only checked by samples. The list is a choice, not a ranking of tafsirs. Change it freely.

**With OpenITI as second library**
- 760 identical questions about passages from both libraries, with keyword search, passage in the top 10: Arabic 31 % in Shamela alone, 36 % in OpenITI alone, 41 % in both. German 19, 23 and 24 %. The last difference is too small to be certain. If the library is known, search only there.
- Persian works are found less often than Arabic ones. For them, search in Persian as well.
- Subjects marked S (3,930 works) come from the same book in Shamela, matched automatically. Subjects marked * (2,935 works) were guessed by a language model. Compared with 266 works whose subject Shamela knows, 76 % were right. 812 works have no subject and are hidden by any subject filter.
- 1,878 works have no page numbers in the source. 717 are uncorrected text recognition.
- Chains exist for eight hadith works in OpenITI (23,635 hadiths). They were transferred from the same hadith in Shamela. In both libraries about 90 % of the names in a chain stand in the text.
- About 2,189 works are in both libraries, so the same passage can appear twice. That is one source, not two.

**Other limits**
- The collection is Shamela's selection. Some authors and schools of thought are missing. A majority among the search results is not a majority among scholars. In one test the book of Taqi al-Din al-Nabhani was not in the collection, only reports about his view.
- The tafsir block shows two passages per work, chosen automatically. A long commentary contains more. An author's own conclusion is recognised by typical phrases and can be missed.
- **In Shamela, chains and parallels exist for ten editions only** (Bukhari, Muslim, Abu Dawud, al-Tirmidhi's Sunan and Ilal, al-Nasai, Muwatta, al-Tayalisi, Ibn al-Jarud twice), about 3 % of the numbered hadiths. Ibn Majah and Musnad Ahmad are missing. The data comes from the metadata of `AuthenticIlm/Shamela4_Full_DB`. We assigned 92 to 98 % of the chains to a passage by the names in the text (all ten chains of the short Ilal). Check: in 74 to 100 % of samples, depending on the book, the passage shares rare wording with its parallels, the neighbouring passage in 9 to 46 %. So single chains can stand at the wrong hadith.
- Critics' statements are shown as the metadata has them, with source and page. In samples 96 % stood on the page named in one edition of Tahdhib al-Tahdhib (Risala), 52 % in Tahdhib al-Kamal. Page numbers differ between editions. The name in front of a statement is sometimes the one quoted, not the one judging. No rank of a narrator decides on its own whether a hadith is authentic.
- `list_occurrences` finds words, not ideas. A passage that treats the topic in other words is missed.
- `check_quotes` confirms the wording only, not the translation or the interpretation.
- Remarks of modern editors can stand in the main text. Authors often quote opinions in order to refute them.
- The texts are digital transcriptions and contain mistakes. The collection contains weak hadiths and differing opinions.
- This is a search tool, not a source of fatwas.
