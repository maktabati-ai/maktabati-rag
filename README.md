<div align="center">

# Maktabati · مكتبتي

**Search thousands of original Islamic works: by meaning, offline, free.**

[Download](https://github.com/maktabati-ai/maktabati-rag/releases/latest) · [Online demo](https://huggingface.co/spaces/Maktabati/shamela-search) · [Guide](docs/GUIDE.md) · [Website](https://maktabati.ai) · [Deutsch](README.de.md)

</div>

> [!IMPORTANT]
> **This is only a search program, not a translation.**
> - **Ask your question in Arabic.** If you do not know Arabic, have it translated first.
> - **The results are original texts**, mostly Arabic, some Persian. You have to translate them yourself.
> - It does not issue fatwas. Please check every passage in the original.
>
> **With a language model it works in your language:** [connect your AI](#connect-your-own-ai). It puts your question into Arabic and explains the results to you. To try it, the demo is available as an MCP server: `https://maktabati-shamela-search.hf.space/mcp`

<div align="center">

<img src="docs/search-page.jpg" alt="The search page: the search field on top, examples to try below it" width="860">

</div>

You ask a question and get the passages that fit, each with author, year of death, volume and page, where the source gives them. Two libraries are searched: **Shamela** (8,587 books) and **OpenITI** (9,507 works), plus the complete Quran. صدقة جارية

- **Search by meaning and keyword.** It also finds passages that are worded differently from your question.
- **Narrow it down** by subject, school of law, period, author, book or your own collection.
- **Search only the Quran.** One button, and only the text of the Quran is searched, without books and tafsirs. [How it works](docs/GUIDE.md#search-only-the-quran)
- **Tafsir and hadith.** A verse in five tafsirs, chains of narrators and parallel hadiths for ten editions in Shamela and eight in OpenITI.
- **Stays with you.** The search runs on your computer, without a cloud and without a graphics card.

## Get started

| Your computer | File from the [latest release](https://github.com/maktabati-ai/maktabati-rag/releases/latest) | How to start |
|---|---|---|
| **Windows** | `Maktabati-Setup.exe` | double-click, Python is already inside |
| **Mac** | `shamela-search.zip` | unpack, double-click `start-mac.command` |
| **Linux** | `shamela-search.zip` | unpack, `bash start-linux.sh` |

> **Note:** The new look and the button “Search only the Quran” are already in the [online demo](https://huggingface.co/spaces/Maktabati/shamela-search). The program for download (2.1.3) gets them with the next version, once they have been tested on Windows.

A page opens where you choose your books. You see the size before you start, and the program does the rest. [More about choosing](docs/GUIDE.md#choose-your-books-by-clicking)

![The page for choosing books: ready-made collections on top, the list of books below](docs/choose-books.jpg)

**Short on space?** `python3 start.py --demo` loads only the Quran and 59 well-known works: about 0.5 GB, plus 2.2 GB for the embedding model and the Python packages. [How it works](docs/GUIDE.md#short-on-space-start-with-the-demo-library)

The program was tested on one Linux computer and, with the demo and small choices of books, on one mini PC with Windows 11. It has not been tested on a Mac yet. The web page comes in English, Arabic, Turkish and German.

## Search well

1. **Ask in Arabic.** Without a language model, the passage we were looking for was among the first ten in 42 % of cases for Arabic questions, 22 % for German and only 4 % for Turkish.
2. **Start wide, then narrow.** The whole library gives the overview. Then limit the search to the book, author or subject.
3. **Check the original.** Every passage comes with a reference to look up.

How much narrowing helps, from another strict test with Arabic questions to Shamela. This is how often the one passage we were looking for was among the first ten results:

| Whole library | Right subject | Right author | Right book |
|---|---|---|---|
| 51 % | 69 % | 89 % | 90 % |

This is a sign, not an absolute measure of quality. [All numbers, limits and what the collection lacks](docs/QUALITY.md)

## Connect your own AI

The search program does not translate, but a language model does: it puts your question into Arabic, searches, reads the passages and explains them in your language. This is optional, the search works without it.

**Try it right away, nothing to install:** enter this address in an AI program that accepts MCP servers by address. No sign-in is needed.

```
https://maktabati-shamela-search.hf.space/mcp
```

Behind it is the small demo with 59 works and the Quran. It is a test offer and may be slow. It sleeps when unused: open the [demo page](https://huggingface.co/spaces/Maktabati/shamela-search) once to wake it.

**With your own books:** install the program and click “Connect my AI”. It shows the finished settings, for example for LM Studio or Claude Desktop.

Language models make mistakes too, so compare with the original. With a cloud model, your question and the passages found are sent to its provider.

[How to connect your AI](docs/GUIDE.md#step-2-connect-your-ai-assistant) · [What we saw with different models](docs/GUIDE.md#local-or-cloud)

## For developers

| | |
|---|---|
| **Data** | [Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2) and [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2) on Hugging Face: texts, vectors, indexes |
| **Search program** | [`skill/shamela-search`](skill/shamela-search): web page, MCP connection and skill for AI assistants |
| **How it is built** | [Decisions, hardware, steps, folders](docs/BUILD.md) |
| **Measurements** | [How we measured](METHODS.md), with limits and mistakes |
| **Your own program** | [Way 5 of the guide](docs/GUIDE.md#way-5-your-own-program) |

> [!IMPORTANT]
> Search by meaning only works with exactly this embedding model: [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16) (2.2 GB). With any other you get no error message, only meaningless results. Put `query: ` in front of every question. Our program downloads the model by itself.

## Take part

The main work of this project is the **databases**: the books, already turned into searchable vectors. So that nobody has to wait for a developer before using them, we add a program that works right away. It is **an example, not the final word**, and everyone is welcome to make it better for all.

- **Something does not work, or you have an idea?** [Open an issue](https://github.com/maktabati-ai/maktabati-rag/issues). You do not need to be a programmer.
- **You can write Python or HTML?** Change the files in [`skill/shamela-search`](skill/shamela-search) and send a pull request. The search page is one file, [`page.html`](skill/shamela-search/scripts/page.html), the search itself is [`kern.py`](skill/shamela-search/scripts/kern.py). [What to watch for](CONTRIBUTING.md)
- **You would rather build your own program?** Please do. The databases are on Hugging Face ([Shamela](https://huggingface.co/datasets/Maktabati/shamela-v2), [OpenITI](https://huggingface.co/datasets/Maktabati/openiti-v2)), and [way 5 of the guide](docs/GUIDE.md#way-5-your-own-program) shows how to begin. Free for non-commercial use.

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
