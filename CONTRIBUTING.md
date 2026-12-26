# Taking part

Thank you for helping. You can write in English, German, Arabic or Turkish.

**Report a problem:** [open an issue](https://github.com/maktabati-ai/maktabati-rag/issues). Tell us your system (Windows, Mac, Linux), what you did and the message in the black window. Please remove personal details such as your user name from it.

**Change the program**

1. Fork the repository and make a branch.
2. The program is in `skill/shamela-search`: `start.py` (download and start), `scripts/chooser.html` (choose books), `scripts/page.html` (search page), `scripts/server.py` (interface), `scripts/kern.py` (search), `scripts/mcp_server.py` (for AI assistants).
3. For trying things out the small demo is enough: `python3 start.py --demo`.
4. Run the check: `python3 windows/check.py skill/shamela-search`. It uses the program packages of the Python it runs with, downloads about 3 GB the first time and works on Linux and Windows.
5. Send a pull request and say in simple words what is better now.

**Please keep these rules**

- Every result shows its source. Texts from the books are never changed or invented.
- The program gives no religious rulings and does not grade narrations.
- It runs offline at home. No tracking, no accounts, no hidden connections.
- Menu texts exist in English, German, Arabic and Turkish. If you cannot write one of them, say so in the pull request.
- Simple words and few buttons: many users are not technical people.
- Free and non-commercial, see [LICENSE](LICENSE).

The installer for Windows is built with `windows/build.sh`.
