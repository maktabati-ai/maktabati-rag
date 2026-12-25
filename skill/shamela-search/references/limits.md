# What to expect

**How we measured.** For each of 174 questions we knew one particular passage. We counted how often exactly this wording was among the results. The whole library of 11.8 million entries was searched, with the question translated into Arabic by a local language model, plus keyword search.

| Language of the question | Passage is first | Among the first 10 |
|---|---|---|
| Arabic | 25 % | 53 % |
| German | 19 % | 45 % |
| Turkish | 15 % | 40 % |
| Turkish, not translated | 2 % | 5 % |

**What the numbers do not mean.** 53 % does not mean that 53 % of the answers are right. Many topics are treated in hundreds of books. Another good passage on the same topic counts as a miss here. They do mean that one single search is not enough to be sure.

**What helps**
- Naming the scholar or book. In one example ("al-Masalih al-Mursala", three books by al-Ghazali) six searches in the whole library found none of the 31 passages that use the term, six searches limited to his books found 18, and `list_occurrences` found all 31. This is a single example.
- A known, correct category. A guessed one makes results worse: the right subject was missing in about one of five questions.
- The language model's translation into good Arabic technical terms. Results depend on it.

**Other limits**
- `list_occurrences` finds words, not ideas. A passage that treats the topic in other words is missed.
- `check_quotes` confirms the wording only, not the translation or the interpretation.
- Remarks of modern editors can stand in the main text. Authors often quote opinions in order to refute them.
- The texts are digital transcriptions and contain mistakes. The collection contains weak hadiths and differing opinions.
- This is a search tool, not a source of fatwas.
