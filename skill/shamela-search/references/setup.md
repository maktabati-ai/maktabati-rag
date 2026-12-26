# Setup

> First version, tested on one Linux computer only. The data set is [Maktabati/shamela-v2](https://huggingface.co/datasets/Maktabati/shamela-v2), the optional second library [Maktabati/openiti-v2](https://huggingface.co/datasets/Maktabati/openiti-v2).

> ## ⚠️ You need exactly this embedding model
>
> # [`nvidia/Nemotron-3-Embed-1B-BF16`](https://huggingface.co/nvidia/Nemotron-3-Embed-1B-BF16)
>
> **Without it, search by meaning does not work.** All books were converted into numbers (vectors) with this model, and your question must be converted with the same one. With any other embedding model you get no error message, only **meaningless results**. It is a separate download of 2.2 GB and is not part of this data set. Put `query: ` in front of every question.
>
> Do not confuse it with the *language model* that writes answers. That one is optional and you can choose it freely.

## What is needed

| Part | Size |
|---|---|
| Texts | 9.4 GB |
| Small vectors (1024) | 12 GB |
| Keyword index | 6.1 GB |
| Search file built from the vectors on your computer | 12 GB |
| **Embedding model `nvidia/Nemotron-3-Embed-1B-BF16` (required)** | **2.2 GB** |
| **Small version in total** | **about 42 GB** |
| Optional: large vectors (2048) | 23 GB, plus 24 GB built from them |
| Optional: fast index for the whole library (recommended if there is space) | 14.6 GB |
| Optional: OpenITI as second library, small version with fast index | 29 GB, plus 8 GB built from it |

Python 3.10 or newer. A graphics card is not required. Tested on one Linux computer with 32 threads and 122 GB of memory (whole library: a search took 2 to 6 seconds without a graphics card) and on one Windows 11 mini PC with 32 GB (demo and a small choice of books only). macOS and computers with 8 GB of memory have **not been tested**.

The small version is enough for Arabic queries: in our test it found as much as the large one.

## The easy way: one command

`python3 start.py` in the folder `shamela-search` (or double-click `start-windows.bat`, `start-mac.command`, on Linux `bash start-linux.sh`) does all steps below: it opens a page to choose the books (`--package classical|early|hadith|all` without the page), shows the space needed, installs, downloads, prepares, starts and opens the page. Run it again after an interruption and for every later start. `--demo` uses a small selection of 59 well-known works, `--openiti` adds the second library (into the folder `openiti` inside the data folder), `--no-fast` saves 14.6 GB (with OpenITI another 9.7 GB), `--yes` does not ask (for assistants: only after the user has agreed to the download). It includes the chains of narrators.

It keeps the embedding model in `shamela-data/model`. If you start `server.py` or `check.py` by hand afterwards, set `HF_HUB_CACHE` to that folder and use the Python in `shamela-data/python`.

## Steps by hand

Ask the user before each download. Choose a folder with enough space and use it in every step (default: `~/shamela-data`). On Windows set the variable with `set SHAMELA_DATA=D:\shamela-data`.

1. Own Python environment and packages:
   ```
   python -m venv shamela-env
   source shamela-env/bin/activate
   pip install -r requirements.txt
   ```
2. Data and embedding model:
   ```
   export SHAMELA_DATA=~/shamela-data
   hf download Maktabati/shamela-v2 --repo-type dataset --include "text/*" "vectors_1024_int8/*" "index/*" "extra/*" --local-dir "$SHAMELA_DATA"
   hf download nvidia/Nemotron-3-Embed-1B-BF16
   ```
   This includes the ready-made keyword index and the fast index. To save 14.6 GB, add `--exclude "index/hnsw*"`.
   `extra/*` holds the chains of narrators (57 MB). To build that file yourself: download the `_meta/*.parquet` files of `AuthenticIlm/Shamela4_Full_DB` and run `python scripts/isnad.py FOLDER_WITH_THE_FILES`. Without this file everything else works.
3. Prepare once. It checks the files and joins the vectors into one file, usually a matter of minutes:
   ```
   python scripts/prepare.py
   ```
   Add `--large` if you downloaded the large vectors too. If an index file is missing, it is built: the keyword index took 20 minutes here, the fast index (`--hnsw`) 33 minutes with 30 threads.
4. Start, then open http://127.0.0.1:8600 :
   ```
   python scripts/server.py
   ```
5. Check with `python scripts/check.py`.

## Second library by hand

```
hf download Maktabati/openiti-v2 --repo-type dataset --include "text/*" "vectors_1024_int8/*" "index/*" "extra/*" "books.json" --local-dir "$SHAMELA_DATA/openiti"
SHAMELA_DATA="$SHAMELA_DATA/openiti" python scripts/prepare.py
SECOND_DATA="$SHAMELA_DATA/openiti" python scripts/server.py
```

`books.json` is required. Both libraries stay separate on the disk and are searched as one. In our measurement the search program used about 12.5 GB of memory with both. OpenITI can also be used alone: set `SHAMELA_DATA` to its folder and leave `SECOND_DATA` out.

## Files the program writes

| File in the data folder | Content |
|---|---|
| `extra/my_collections.json` | your own collections of books (page `/collections`) |
| `openiti/extra/my_subjects.json` | subjects you chose for OpenITI works (page `/subjects`) |

Copy them if you move to another computer. Everything else can be downloaded or built again.

## Settings (environment variables)

| Name | Meaning | Default |
|---|---|---|
| `SHAMELA_DATA` | data folder | `~/shamela-data` |
| `SECOND_DATA` | data folder of the second library (OpenITI) | none |
| `PORT`, `HOST` | address of the search program | `8600`, `127.0.0.1` (only this computer). For the home network add its address: `127.0.0.1,192.168.1.20` |
| `DEVICE` | `cpu`, `cuda`, `cuda:1` | chosen automatically |
| `THREADS` | processor threads per search | up to 8 |
| `PRECISION` | number format of the embedding model without a graphics card: `32` (faster on most processors) or `16` (about 2 GB less memory, same results) | chosen by itself |
| `LLM_URL`, `LLM_MODEL`, `LLM_KEY` | language model for the web page (OpenAI-compatible). Only the page needs it, not this skill | `http://127.0.0.1:8090/v1` |

There is no password. Do not open the program to the internet.
