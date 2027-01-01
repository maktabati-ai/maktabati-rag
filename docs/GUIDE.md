# Using Shamela with your AI assistant

[Deutsche Fassung](ANLEITUNG.de.md)

> ## ⚠️ You need exactly this embedding model
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Without it, search by meaning does not work.** All books were converted into numbers (vectors) with this model, and your question must be converted with the same one. With any other embedding model you get no error message, only **meaningless results**. It is a separate download of 2.2 GB and is not part of this data set. Put `query: ` in front of every question.
>
> Do not confuse it with the *language model* that writes answers. That one is optional and you can choose it freely.

As of 26 December 2026, first version. Tested on one Linux computer only, with a local model.

The data is on Hugging Face: [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2) and, as an optional second library, [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2).

## What it is and what it gives you

### Think of it as a librarian

You ask a question, and the librarian walks to the shelves and comes back with the pages that fit, each with book, author, volume and page. You do the reading and judging yourself. It is **not an all-knowing machine and does not issue fatwas**. It is a tool for research and for looking things up.

### What is the advantage over having all the books as plain text?

| Books as plain text | This library |
|---|---|
| You find only the exact word you type | It searches by **meaning** and also finds passages in different wording, combined with keyword search |
| You must know the Arabic term | You can ask in your own language, and a language model turns the question into Arabic |
| You open book after book | 8,587 books at once, in seconds |
| You must work out where a passage comes from | Every result has author, year of death, volume and page, where the source gives them |
| Hard to narrow down | Filter by subject, school of law, period, author, single book or your own collection of books |
| Too large for an AI assistant to read | The assistant receives only the fitting passages and can answer with references instead of from memory |

Plain text is still better for reading a whole book from beginning to end. For that, open the book itself.

### At home, without the cloud

After downloading, everything runs **offline on your own computer**: no subscription, no fees per question, no account, and your questions stay with you. A graphics card is not required. Only if you choose to connect a cloud model (such as Claude or ChatGPT) are your question and the passages found sent to its provider.

### How to search well

**Use both ways together: first the whole library, then a narrowed search.** The whole library gives you an overview of who wrote about your question. Then narrow the search to read a certain scholar, school of law, period or book itself. In the whole library, one particular passage was among the first ten results for 51 % of our test questions, in the right book for 90 %.

1. **Name the scholar or the book.** Example: al-Ghazali on *al-masalih al-mursala*. Searching the whole library found none of 31 known passages, searching only his books found 18, and the list of occurrences found all 31. This is a single example.
2. **Choose the subject if you are sure of it.** With the correct category, Arabic questions reached 69 % instead of 51 % in the first ten, with subject and period 80 %. A wrong category hides the right passage.
3. **Choose the period.** For a classical tafsir, select the category Tafsir and authors who died up to 600 AH: 47 books, including al-Tabari (d. 310).
4. **The early generations.** The period 1–300 AH contains works from the time of the Tabi'un and those after them, for example the tafsirs of Mujahid (d. 104), Muqatil (d. 150) and Sufyan al-Thawri (d. 161). Many of their sayings are preserved only in later collections such as al-Tabari's, so select 301–600 as well.
5. **Prefer early works.** This setting moves older authors up instead of hiding later ones. It helps if you want early sources first. In our test it did not clearly increase the number of correct results, and earlier does not mean more correct.
6. **Ask precisely, one thing at a time, preferably in Arabic**, or let a language model translate. Name the term, the verse or the case you mean. For Turkish, translation is essential. If you have already limited the search to one scholar's books, leave his name out of the question: this found slightly more in a small test (19 instead of 17 of 21 questions), which can be chance.
7. **Nothing found?** Rephrase and search again. "Not found" never means "does not exist".

### Search only the Quran

*Already in the online demo. In the program for download from the version after 2.1.3.*

Use this to find verses on a topic or to compare verses with each other. Only the text of the Quran is searched (6,236 verses), no books and no tafsirs.

- **On the web page:** click "Search only the Quran" below the search field. The other filters do not apply then. "Books and Quran" takes you back.
- **With your AI (MCP):** just say it, for example: "Search only the Quran for verses about patience." The assistant then sets `quran_only` to `true` in the tool `search_shamela`. This cannot be combined with subject, school of law, period, books or collection.
- **On the command line:** `python scripts/shamela.py search "الصبر عند المصيبة" --quran-only`

Ask in Arabic here too. If you want to know what the scholars say about a verse, search in "Books and Quran" and write surah and number, for example `Baqara 183`. Then you get the tafsirs. The search goes by meaning and shows the closest verses, not every verse on a topic.

## How the parts fit together

1. **Database:** texts, vectors and search indexes. Nothing to adjust here.
2. **Embedding model (Nemotron):** turns your question into numbers that match the books. Required.
3. **Search program:** searches the database, with filters and keyword search.
4. **Connection:** gives your assistant eight tools: search, find books of a scholar, list all occurrences of a term, look up a verse in fixed tafsirs, show chains of narrators, show statements about a narrator, read on, check quotations.
5. **Language model:** reads the passages and writes the answer. Optional and freely chosen.

You do not have to train a model or load the database into it.

| Part | Size |
|---|---|
| Texts | 9.4 GB |
| Vectors, large (2048) or small (1024) | 23 GB or 12 GB |
| Fast search index (optional) | 14.6 GB |
| Keyword index | 6.1 GB |
| **Embedding model `nvidia/Nemotron-3-Embed-1B-BF16` (required, separate download)** | **2.2 GB** |
| Chains and narrators (optional) | 57 MB |

The program also builds a search file on your computer, so plan about 42 GB for the small version or 57 GB with the fast index. A graphics card is not required: without one a search took 2 to 6 seconds on our computer (AMD Ryzen 9 9950X, 128 GB memory). The search program used about 14 GB of memory. Weaker computers have not been tested.

> **Chat in your own language, with the original sources.** Connect the library to a language model on your computer, through MCP or the skill. Then you ask in your language, the model searches the books, reads the original passages it finds and explains in your language what they say, with book and page. It is like handing a language model an Arabic book and asking what it says about your question.
>
> **The library itself does not translate.** It is a search in the sources and shows the original texts in the original language, mostly Arabic, some Persian. Only the language model translates and explains, and only the passages found. It is not meant for translating whole books. A language model can make mistakes, so always compare with the original.

## Choose your books by clicking

You do not need the whole library. At the first start a page opens in your browser. It is reachable only from your own computer, and nothing is downloaded before you press the button. At the beginning nothing is chosen. Exactly what has a tick is downloaded, and the bar at the bottom always shows how many books you have chosen and how large they are.

![The page for choosing books](choose-books.jpg)

1. **Switch between the two libraries at the top.** Your ticks in the other library stay. Many works are in both.
2. **Tick whole groups:** ready-made collections or subjects. Another click takes the group out again. A dash in the box means that only some of its books are chosen.

| Collection | Shamela: books | Download | Disk | OpenITI: works | Download | Disk |
|---|---|---|---|---|---|---|
| Whole library | 8,587 | 44 GB | 62 GB | 9,507 | 31 GB | 45 GB |
| Classical heritage, authors up to 1300 AH | 4,554 | 22 GB | 29 GB | 6,661 | 14 GB | 27 GB |
| Early works, authors up to 600 AH | 2,306 | 17 GB | 16 GB | 3,272 | 6 GB | 15 GB |
| Hadith and tafsir of all periods | 1,779 | 9 GB | 20 GB | 2,155 | 16 GB | 16 GB |

3. **Or look for single books:** narrow the list to a period or subject, search for a title or author in Arabic (in OpenITI also in Latin letters), and tick single books or all books in the list. Search and filters only change what you see, not your choice.
4. **Books without a year of death** are a group of their own (2,428 books in Shamela, 1,008 works in OpenITI, many by authors of today). They are not part of the collections up to 600 and up to 1300.

The figures are for one library alone and include the embedding model; the space also includes the program. With both libraries these come only once. In OpenITI some subjects were guessed by a language model (marked *) and 812 works have none. The program packages are downloaded in addition. The Quran is always included.

**Only the books you choose are searched, all with their full text.** If you do not find something, it may be in a book that you left out.

**Why is the download sometimes larger than the books you chose?** One data file holds several books. In Shamela the files are sorted by subject, in OpenITI by year of death. The program loads every file that contains at least one of your books, keeps these books and deletes the rest at once. Files without any of your books are not downloaded.

**Changed your mind?** On the search page click “Choose other books”, or run `python3 start.py --choose`. The page opens again with your last choice. Files whose books stay the same are not downloaded again. The new choice gets its own folder; the program does not delete the old one (for example `own-…`, `classical` or `openiti-own-…` in `shamela-data`), you can delete it yourself. Without a browser: `python3 start.py --package classical` (or `early`, `hadith`, `all`); with `--openiti` you get the same part of OpenITI too.

## Short on space? Start with the demo library

You do not need the full 62 GB to begin:

```bash
python3 start.py --demo
```

This uses the complete Quran and 59 well-known works, including five tafsirs (al-Tabari, al-Baghawi, al-Razi, al-Qurtubi, Ibn Kathir). It needs about 0.5 GB for the library data, 2.2 GB for the embedding model and space for the Python packages (up to about 6 GB). It is free, there is no subscription.

**It also comes with the MCP server.** Your own assistant can search the demo library and look up a verse directly in the five tafsirs ([way 2](#way-2-mcp-the-socket-for-tools)). The MCP server runs on your computer. There is no online MCP service.

**The [online demo](https://huggingface.co/spaces/Maktabati/shamela-search) is only an example.** It runs on a free server with little computing power and has no language model. The data and the program are open: you can build your own page or app on top of them ([way 5](#way-5-your-own-program)), for non-commercial use.

## Step 1: Install and start with one command

**Windows:** download `Maktabati-Setup.exe` from the [latest release](https://github.com/maktabati-ai/maktabati-rag/releases/latest) and double-click it. Python and all program packages are inside, administrator rights are not needed. Windows may warn about an unknown program, because the file has no paid signature: click “More info”, then “Run anyway”. Afterwards you start the search with the Maktabati icon on the desktop. A black window opens as well; keep it open while you search. To remove it, use the Windows settings; your books stay in the folder `shamela-data` until you delete it.

**Linux and Mac** (and Windows without the installer): you need [Python](https://www.python.org/downloads/) 3.10 or newer, up to 62 GB of free space (less if you choose only some of the books) and time for the download.

1. Download `shamela-search.zip` from the [latest release](https://github.com/maktabati-ai/maktabati-rag/releases/latest) and unpack it.
2. Open the folder `shamela-search`. (If you downloaded the whole repository, it is `skill/shamela-search`.)
3. Start it:

| System | How |
|---|---|
| Windows without the installer | double-click `start-windows.bat` |
| Mac | double-click `start-mac.command` |
| Linux | `bash start-linux.sh` |

A page opens where you [choose your books](#choose-your-books-by-clicking) and see how much space they need. Then it installs everything, **including the embedding model**, downloads the library, prepares it and opens the search page. If the download stops, start it again and it continues. Next time the same click opens the library, without a new download.

- **Just want to try it?** `python3 start.py --demo` uses the Quran and 59 well-known works (0.5 GB of library data).
- **The second library too?** Tick it on the page for choosing books, or use `python3 start.py --openiti`, which adds all of OpenITI with 9,507 works (about 29 GB to download, 37 GB on the disk). You only need this once. Later starts find it by themselves.
- **Less space?** `python3 start.py --no-fast` saves 14.6 GB (with OpenITI another 9.7 GB), but searching the whole library takes longer.
- **Another drive?** Set the variable `SHAMELA_DATA` to a folder there first.

**Installing a new version (Windows):** install it over the old one, your books stay. Before that, close the black window and completely quit AI programs that use Maktabati, for example Claude Desktop (also next to the clock).

Everything is in one folder (`shamela-data` in your home folder). To remove it, delete that folder. Every single step by hand: [setup.md](../skill/shamela-search/references/setup.md).

*Tested so far: a completely fresh installation with the demo on one Linux computer and on one Windows 11 mini PC (Ryzen 7 5825U, 32 GB of memory, no graphics card), there also a small choice of books from both libraries. Not tried yet: Mac, computers with only 8 GB of memory, and the whole library on Windows. If something fails, please tell us.*

## Step 2: Connect your AI assistant

**You do not have to use our search page, and nothing has to be downloaded twice.** The program from step 1 downloads the books; the page in the browser is for choosing and trying them out. You can search just as well with your own AI. It uses the same books that you chose in the program, also if you downloaded them on Windows with `Maktabati-Setup.exe`.

**The easiest way:**

1. Start Maktabati and keep the black window open.
2. Click **“Connect my AI”** on the page. It shows the finished text with the right paths for your computer.
3. Copy the text, paste it into the settings of your AI program and restart that program.

You can then close the page in the browser, but not the black window. If you choose other books later, the AI searches those.

Here are all the ways in detail, choose **one**. Replace `/PATH/TO` with the full path of your folder. If you used the Windows installer, take the finished text from the program instead.

| You have … | Way |
|---|---|
| no AI program at all | **web page** (way 1) |
| a local model, for example in LM Studio | **MCP** (way 2) |
| Claude Desktop, Claude Code, Codex or the ChatGPT desktop app | **MCP** (way 2) or **skill** (way 3) |
| ChatGPT or Claude in the browser only | **copy and paste** (way 4) |
| your own program | **interface** (way 5) |

### Way 1: Only the web page

Open http://127.0.0.1:8600, ask, read. The menu comes in English, Arabic, Turkish and German. The books stay in Arabic, they are not translated. At the top you see which books are on your computer. You can narrow the search by subject, school and period, choose “List of books” to search only in certain books, or put together your own collections (see below). It is an example: feel free to change it (`skill/shamela-search/scripts/page.html`).

It also works without a language model, preferably with questions in Arabic. With a local language model (setting `LLM_URL`, see [setup.md](../skill/shamela-search/references/setup.md)) the page understands questions in other languages better and can write an answer with references. It cannot handle follow-up questions yet. Use way 2 or 3 for that.

### Way 2: MCP, the socket for tools

Through MCP your assistant receives eight tools and searches by itself. It gets the original passages and can translate and explain them in your language.

**LM Studio (local, no cloud):** open the “Program” tab on the right, choose `Install > Edit mcp.json` and enter:

```json
{
  "mcpServers": {
    "shamela": {
      "command": "python3",
      "args": ["/PATH/TO/maktabati-rag/skill/shamela-search/scripts/mcp_server.py"]
    }
  }
}
```

The model must be able to use tools. Set a large context length, because every search returns several thousand tokens of text.

**Claude Desktop:** Settings > Developer > Edit Config opens the right file (`claude_desktop_config.json`); its folder differs between versions. Enter the same block there, then quit the program completely and start it again.

**Claude Code:**
```bash
claude mcp add shamela -- python3 /PATH/TO/maktabati-rag/skill/shamela-search/scripts/mcp_server.py
```

**Codex and the ChatGPT desktop app** (according to OpenAI they share the same settings):
```bash
codex mcp add shamela -- python3 /PATH/TO/maktabati-rag/skill/shamela-search/scripts/mcp_server.py
```

**Hermes Agent:**
```bash
hermes mcp add shamela --command "python3" --args "/PATH/TO/maktabati-rag/skill/shamela-search/scripts/mcp_server.py"
```
Confirm the question about the eight tools with `y`. `hermes mcp test shamela` checks the connection.

On Windows the program is often called `python` instead of `python3`. Write paths in JSON with double backslashes there: `C:\\folder\\…`.

**Are the books on another computer in your home network?** Then this computer needs only the program, not the books. Start the search on the other computer so that it can be reached in your network (`HOST`, see [setup.md](../skill/shamela-search/references/setup.md)), and in the block add a comma after `args` and `"env": {"SHAMELA_URL": "http://ADDRESS:8600"}`. The search has no password, so open it only in your own network.

**Check:** ask “Search Shamela for شروط العمل بالمصلحة المرسلة and give the references”. The assistant must visibly use the tool `search_shamela`. If it does not, it is answering from memory.

### Way 3: Skill, the assistant reads the instructions itself

A skill is a folder with instructions for the assistant. It suits assistants that may run commands on your computer. Copy the whole folder `skill/shamela-search` to:

| Program | Folder |
|---|---|
| Claude Code | `~/.claude/skills/shamela-search` |
| Codex | `~/.agents/skills/shamela-search` |

Then write, for example: “Set up the Shamela search” or “What does al-Ghazali say about …? Search Shamela”. The assistant checks what is missing and is told to ask before every download. This is the most convenient way if you are not used to commands.

Uploading the skill in the browser is not enough: it contains no books, and an assistant in the browser cannot reach your computer.

### Way 4: Copy and paste, works with any model

Search on the web page, copy the fitting passages with their references and paste them into your language model together with the prompt from step 3. This also works with ChatGPT or Claude in the browser.

### Way 5: Your own program

Your program sends the search to `http://127.0.0.1:8600/api/suche` and passes the results to any language model, local or in the cloud:

```json
{"frage": "شروط العمل بالمصلحة المرسلة", "anzahl": 8, "epochen": ["h0001_0300", "h0301_0600"]}
```

(`frage` = question, `anzahl` = number of results, `epochen` = periods)

### Local or cloud?

| | Local model | Cloud model |
|---|---|---|
| Your question and the passages found | stay with you | go to the provider |
| Cost | none per question | usually a subscription or a price per use |
| Internet | not needed | needed |
| Computer | should be powerful | only has to manage the search |

The database itself stays on your computer in both cases. The search address has no password, so do not open it to the internet.

**What we have tested so far:** the web page, and the connection: on Linux with our own test program and a local model, on Windows 11 with a test script that uses exactly the text from “Connect my AI”. We also tried two real AI programs on Windows 11, see below. LM Studio, Codex and ChatGPT are described according to their makers' instructions (read on 25 December 2026) but **have not been tried** with our connection yet. Feedback is welcome.

**What we saw with real AI programs (26 December 2026).** Three questions: the tafsirs on 2:183, al-Nawawi on intention, which mountain al-Judi is. An AI assistant compared the answers with the passages found, not a scholar. It is not an equal comparison: Claude ran once per question and still with the old rules, Hermes twice with the improved ones. Take it as a hint, not as a measurement.

| | Claude Desktop (Opus 5.6, cloud, version 2.1.1) | Hermes Agent with Glimmer 1.5 30B (local, improved rules) |
|---|---|---|
| Searches the library by itself | yes | yes |
| The references it names exist | all | all |
| Mistakes in the explanation | no wrong interpretation found, but some views left out | several: misread passages, distorted names, views left out |
| Checked quotations with `check_quotes` | for every question | only for some |

**The library supplies the passages, the interpretation comes from the language model.** In our small comparison two AI programs had the same library, but did not explain the passages equally well. Claude also searched more, and more precisely, using prior knowledge too, and did not always mark its own knowledge in the conclusion. So the choice of model matters a lot. **Always read important passages in the original.**

## Step 3: Add the ready-made prompt

It is the section “Rules” in [SKILL.md](../skill/shamela-search/SKILL.md). Copy that whole section into the field “system prompt” or “instructions”. Some programs take it over through MCP by themselves, but do not rely on it. With the skill (way 3) this step is not needed.

The most important rules in it:
- answer only from passages found, never from memory
- split questions with several parts and search each one in Arabic
- give work, author and reference for every statement
- show different views side by side, with no ruling of its own
- check every Arabic quotation against the original before answering
- say honestly when nothing was found

## What you can do with it, with examples

| You want to … | On the web page | Ask your assistant, for example |
|---|---|---|
| find passages on a topic | type your question | “What do the books say about how a student should treat a teacher?” |
| understand a verse | write surah and number (“Baqara 183-185”, “2:183”), or ask about a word in it | “What does والعصر in 103:1 mean? Show the tafsirs” |
| see the **chain of narrators (isnad)** of a hadith | button “Chain and parallels” under the hadith | “Show the chain of the hadith on intentions in Sahih Muslim” |
| read about a **narrator** | tap the name in the chain | “What did the critics say about Yahya ibn Said al-Ansari?” |
| find the **same hadith elsewhere** | listed below the chain | “Where else does this hadith stand?” |
| ask one scholar only | “List of books”, then type the name | “What does al-Ghazali say about …? Search only his books” |
| find every mention of a term | not available there yet | “List all places where الاستصلاح stands in al-Mustasfa” |
| check a quotation | not available there yet | “Does this sentence stand like this in the book?” |
| search only in **your own collection** of books | choose the collection above the search | “Search only in my collection New legal questions” |
| read on | button “Read before and after” | “Show what comes before and after” |

### Your own collections

You can put books together under a name of your own, for example “New legal questions”, and then search only in them.

1. On the search page tap **“Create and edit your own collections”**.
2. Enter a name and tap “Create”.
3. Search below by title, author or subject and tap **+**. “Add all shown” takes the whole list, for example all books of one scholar.
4. Back on the search page, tap the collection. Then only its books are searched. You can choose several collections at once. Other filters do not apply then.

A shortcut: pick books under “List of books” and tap “Save selection as a collection”. A book can be in several collections, also from both libraries. Nothing is computed again, and the books are not changed. The collections are stored only on your computer, in `extra/my_collections.json` in the data folder. The small trial does not have this function.

### With OpenITI as the second library

- Above the search you choose **Both, Shamela or OpenITI**. Both finds the most. If you know where the book is, the single library is more precise.
- Many OpenITI works have no subject in the source. The mark behind the subject shows where ours comes from: **S** = taken from the same book in Shamela, **\*** = guessed by a language model (about one in four is wrong), **✎** = chosen by you. 812 works have none and are missing as soon as you choose a subject.
- **“Sort books into subjects yourself”** shows these works as a list. Choose a subject, and it is saved at once. You can undo it.
- 1,878 OpenITI works have no page numbers in the source. The reference then names the chapter or number and says بلا رقم صفحة (no page number).
- Works marked “text recognition” contain many reading errors.

### Chains of narrators, step by step

1. Search for the hadith, preferably in Arabic and with the subject “Hadith”, for example: `إنما الأعمال بالنيات`.
2. If a chain is known, the button **“Chain and parallels”** stands under the passage.
3. The chain runs from the companion to the author of the book. Next to each name stands the rank given by Ibn Hajar.
4. Tap a name to read what the hadith critics said, each with book and page.
5. Below the chain are other places with the same hadith. Tap one to read it.

**Good to know:** The button exists only for ten editions: al-Bukhari, Muslim, Abu Dawud, al-Tirmidhi (Sunan and Ilal), al-Nasai, Muwatta Malik, al-Tayalisi and two editions of Ibn al-Jarud. If you see no button, search for the hadith in one of them. With OpenITI, eight of its hadith works have the button too. Ibn Majah and Musnad Ahmad have no chains in the source. The chains were assigned automatically and can contain mistakes. A chain is not a grading of the hadith. The file with the chains (57 MB) comes with the installation.

## Recommended settings

| Setting | Recommendation | Reason |
|---|---|---|
| Results per search | 8 | more text tends to confuse small models (experience, not measured) |
| Subject | leave open unless you are sure | automatic choice was wrong for 1 in 5 questions |
| Keyword search | on | helps with Arabic queries |
| Language of the search | Arabic | the language model translates the question |
| Prefer early works | off, choose a period if needed | no clear gain in correct results |
| Temperature | 0 or low | less free invention |

## Limits

- One particular passage was among the first ten results for 53 % of Arabic, 45 % of German and 40 % of Turkish questions, translated into Arabic by a language model. Turkish without translation: 5 %. Other good passages count as misses. All numbers: [METHODS.md](../METHODS.md).
- Three language models (12B to 31B) found passages about equally well in a second test. Searching in the right book, author or subject helped far more than changing the model. Turkish must be translated into Arabic first.
- The numbers are a sign that the basic search works, not an absolute measure. A passage was picked first, then a question was written for it, only that passage counts, the filters were always correct, and no scholar has checked the questions or results.
- The collection is Shamela's selection. Some authors and schools of thought are missing. A majority among the results is not a majority among scholars.
- A language model can draw wrong conclusions even from good passages. The check confirms only the wording of a quotation, not its translation or interpretation.
- Notes by modern editors can stand in the main text.
- The program gives no fatwa. Read every important passage in the original and take personal questions to a scholar.
