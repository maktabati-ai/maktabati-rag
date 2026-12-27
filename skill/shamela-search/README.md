# shamela-search

A skill that lets an AI assistant search 8,587 Arabic Islamic books (optionally 9,507 more works from OpenITI) and the Quran on your own computer and answer with references. Non-commercial, صدقة جارية.

The assistant reads `SKILL.md` and helps with installing, searching and answering. The books are not in this folder. They have to be downloaded once (small version about 42 GB in total, 57 GB with the fast index, see `references/setup.md`).

**Required: the embedding model [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16) (2.2 GB, separate download).** With any other embedding model the results are meaningless.

**Start:** double-click `start-windows.bat` or `start-mac.command`, on Linux run `bash start-linux.sh`. A page opens where you choose the books: the whole library, a period, a subject or single books. Then it installs everything and opens the search page. `python3 start.py --openiti` adds the second library.

- `SKILL.md`: instructions for the assistant, with all rules for answering
- `references/`: setup, connecting chat programs, honest limits
- `scripts/`: search program with web page, command line, MCP connection, preparation, check

Not a source of fatwas. License of code and data: CC BY-NC-SA 4.0.

**First version.** Tested on one Linux computer only. Not yet tried on a second computer, on Windows or macOS, or with Claude, ChatGPT and Codex. Feedback is welcome.
