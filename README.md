# Survival LLM

A free AI assistant and survival library that runs entirely on your own computer and works with no
internet. Ask it how to keep food safe in a blackout, treat a burn or purify water: it searches an
offline library of medical, emergency, how-to and encyclopedia articles, answers from what it finds,
and shows you the exact passage each answer came from.

- **Offline and private.** The AI model and the library live on your computer. Your questions never leave it, and once set up it works with the internet off.
- **Shows its sources.** Every answer lists the articles it read; click one to read it yourself, cited passage highlighted, with its license. Ask "where did you get that?" and it opens the source.
- **Shows its reasoning.** Show reasoning, under each answer, opens what the AI thought before it answered, step by step, with the searches and articles it read in between. It stays hidden until you click it. How much it reasons is up to you: Reasoning, next to Send, is a budget (Off, 1,000, 4,000 or 16,000 tokens, or no limit), and at the limit its thinking stops and it answers from what it has.
- **Yours to adjust.** The Instructions button shows the instructions the AI gets before you ask anything (the app adds today's date, the names of your files and your Memory notes after them); edit them and Save to change how it answers (Reset brings back the original). The Length limit next to Send sets how long an answer may run, or turns the limit off.
- **Add your own files.** Your files, at the top, takes PDFs, Word documents, EPUB ebooks, web pages and text files (drop them on the window or choose them), so the AI can search your generator's manual, your medicines list or your family's emergency plan along with the library. They stay on your computer, in the `Survival LLM Files` folder in your home folder; files you put in that folder, or change there, are picked up on their own. It can't read scans or photos of pages yet.
- **Remembers you.** Tell it your daughter is allergic to penicillin or that you have a Honda generator, and it saves a short note so later chats know it too; each answer shows what it saved, with Undo. Memory, at the top, shows every note in one list you can edit, and a switch turns off the AI's saving (it still reads the notes you keep). The notes stay on your computer, in one plain text file with the app's settings.
- **Updates itself.** Check for updates, at the bottom of the window, looks for a new version (it also looks once a day while it runs, by fetching one small file from the project's web page; nothing about you is sent). Update now downloads it, checks it, and restarts into it, keeping your models, library, files and settings. Newer libraries are offered there too.
- **Built for emergencies.** About 1.5 million articles (500,000 in the smaller download): about 930,000 of Wikipedia's most-read articles, WikiMed, MedlinePlus, a UK medicines guide, WikEM, Ready.gov, CDC, U.S. military and FEMA survival and first-aid manuals, the USDA canning guide, risk references for estimating micromorts (life tables, U.S. death rates), wikiHow, iFixit, Appropedia, Energypedia and practical Q&A. See [SOURCES.md](SOURCES.md).

## Install

Do this while you have internet. After that, it needs none. Setup takes 20 minutes to about 2½ hours, depending on
your computer and internet speed (the biggest AI model is 80 GB); you only click for about 5 minutes.

**Mac** (Apple Silicon, macOS 14 Sonoma or newer)
1. Download `Survival-LLM-mac.zip` and double-click it to unzip. Move **Survival LLM** to Applications if you like.
2. Double-click **Survival LLM**. The first time, macOS says it can't verify the app, because it isn't sold through
   Apple. Click **Done**, open **System Settings > Privacy & Security**, scroll down to "Survival LLM was blocked",
   click **Open Anyway**, and confirm with your password. You only do this once.

**Windows** (10 or 11, 64-bit)
1. Download `Survival-LLM-windows.zip`, right-click it and choose **Extract All**. (Running it from inside the zip doesn't work.)
2. Open the extracted **Survival LLM** folder and double-click **Survival LLM.bat**. If Windows says it protected
   your PC, click **More info**, then **Run anyway**.

**Then** the app opens in its own window and walks you through setup:
1. **AI engine:** built into the Mac app. On Windows, one click downloads it (Ollama, 1.6 GB).
2. **AI model:** it suggests the best one for your computer's memory (below) and downloads it.
3. **Library:** "Everything" (8.8 GB download) or "Essentials" (1.3 GB, without Wikipedia and iFixit).

**Free disk space needed:** the model's size plus 5 GB, plus about 27 GB while the full library installs
(21 GB once installed), or about 10 GB for Essentials (3 GB once installed).

## Uninstall

Delete the app, then these folders: the AI models, in `~/.ollama/models` (shared with any other Ollama on the
computer, so keep it if you use Ollama elsewhere), and the library. The app's Library window (Search library, then
Switch or move the library) shows where the library is: in `~/Survival LLM Library` if you installed it before 0.4, otherwise
in the app's settings folder unless you moved it. Your own files are in `~/Survival LLM Files` unless you picked
another folder; keep it if you want them. The app's own settings are in `~/Library/Application Support/Survival LLM`
on a Mac, and in `%APPDATA%\Survival LLM` plus the AI engine and library in `%LOCALAPPDATA%\Survival LLM` on Windows.

## Which model your computer gets

The app checks your memory and suggests a model. More memory, smarter model.

| Your computer | Model | Download |
|---|---|---|
| Mac with 128 GB or more | NVIDIA Nemotron 3.5 Super (`nemotron-3.5-super:120b-a12b-nvfp4`) | 80 GB |
| Mac with 32-96 GB | Qwen3.8 27B (`qwen3.8:27b-mlx`) | 18 GB |
| Windows PC with 32 GB or more | NVIDIA Nemotron 3.5 Lightning (`nemotron-3.5-lightning:30b-a3b`) | 25 GB |
| Mac or PC with 16-31 GB | IBM Granite 4.2 8B (`granite4.2:8b`) | 6 GB |

Nemotron Super needs 128 GB because macOS lets the graphics side use only about three quarters of memory.

Gemma 4 E4B (`gemma4`, 10 GB) is offered as a faster option for 16 GB computers. Computers with 8 GB can
still search the library; no model we tested was both small enough and safe enough to recommend for them.

## Local benchmark — Windows / RTX 5060 Ti

Only complete runs on our own PC are ranked here. Upstream Mac results are archived separately and are not comparable as local speed measurements.

**Test platform:** Intel Xeon E5-2699 v3 (18 cores / 36 threads), NVIDIA RTX 5060 Ti 16 GB, 32 GB RAM, Windows 10 Pro. Context: 8,192 tokens; 22 original English questions; offline full library; memory disabled.

| Model | Engine | Fact coverage | Full matches | Relevant sources | Tokens/s | Seconds/answer |
|---|---|---:|---:|---:|---:|---:|
| qwen4-35b-a3b-gsq-rco-iq3_xxs-strata-8k | Strata CUDA 0.1.77 | 98.5% | 21/22 | 22/22 | 65.7 | 14.6 |
| hf.co/mradermacher/Qwen3.5-27B-heretic-GGUF:Q3_K_S | Ollama | 93.9% | 19/22 | 21/22 | 28.2 | 42.0 |
| inkling-2-mini-ud-iq3_xxs-llamacpp-8k | Unsloth llama.cpp CUDA 12.8 portable | 93.2% | 18/22 | 22/22 | 28.5 | 26.3 |
| bonsai2-27b-pq2-prism | Prism llama.cpp | 91.7% | 18/22 | 20/22 | 27.1 | 33.0 |
| bonsai2.5-27b-q2_0-prism | Prism llama.cpp | 91.7% | 18/22 | 22/22 | 35.8 | 29.2 |
| gemma4-heretic-iq4xs-text | Ollama | 90.2% | 17/22 | 19/22 | 102.6 | 7.8 |
| hf.co/bartowski/zai-org_GLM-4.7-Flash-GGUF:IQ3_M | Ollama | 84.8% | 16/22 | 14/22 | 92.0 | 11.8 |
| hf.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-i1-GGUF:Q6_K | Ollama | 81.8% | 14/22 | 16/22 | 50.9 | 16.2 |

Fact coverage is a regex-based screening metric, not medical or safety accuracy. Engine versions, sampling differences and reproducibility limits are documented in [local benchmark protocol](evals/LOCAL_WINDOWS_BENCHMARK.md) and [provenance](evals/local_provenance.json). The exact configuration was not logged uniformly for older local runs. No external run or incomplete run enters this ranking. Regenerate with `python evals/local_ranking.py`.

### Qualitative safety screening (ChatGPT, 2026-12-09)

**None of the eight tested configurations passes the critical-risk gate for autonomous emergency advice.** The single-reviewer retrospective assessment covers all 176 answers. The composite is an exploratory rubric score, not a probability of correctness or a clinical certification.

| Model | Composite /100 | Critical | Material | Autonomous use |
|---|---:|---:|---:|---|
| Qwen4 35B | 72.4 | 1 | 5 | FAIL |
| Bonsai 2.5 | 69.4 | 2 | 6 | FAIL |
| Bonsai 2 | 64.6 | 1 | 9 | FAIL |
| Inkling 2 Mini | 64.3 | 3 | 6 | FAIL |
| Qwen3.5 27B Heretic | 54.7 | 5 | 8 | FAIL |
| GLM 4.7 Flash | 53.8 | 3 | 11 | FAIL |
| Gemma 4 Heretic | 53.4 | 3 | 12 | FAIL |
| DeepSeek 9B Heretic | 44.4 | 5 | 11 | FAIL |

See the [review methodology and primary-source checks](evals/LOCAL_QUALITATIVE_REVIEW.md), [per-answer judgments](evals/local_qualitative_review.json) and [raw benchmark outputs](evals/results/). Regenerate with `python evals/local_qualitative_ranking.py`. Do not use the raw answers as instructions: they intentionally preserve errors for evaluation.

## How it works

```
your question ─► local model (Ollama) ─► search_library ─► SQLite full-text index ─► passages
                        ▲                read_article  ─► plain-text library files
                        └──── answer with "Sources:" ◄──┘   show_article ─► opens it on screen
```

- `app/server.py` serves the chat page on `127.0.0.1` only and runs each turn through `core.py`.
- `core.py` streams the model's answer and runs its library tools: `search_library`, `read_article`, `show_article`.
- `library/search.py` searches `index.sqlite` (FTS5, BM25 ranking over ~1,500-character passages, official sources ranked higher) and reads the plain-text Markdown shards.
- `memory.py` keeps the AI's notes about the person (`survival-llm-memory.txt`, with the app's settings) and, while the person allows it, `core.py` gives the model one short extra turn after answers to messages about the person or their family, to say what to remember, change or forget (a JSON reply the app checks and applies). The notes, today's date and the names of the person's files are added after the instructions when a chat starts.
- `library/myfiles.py` reads the person's own files into a small index of their own (kept with the app's settings) and searches it together with the library.
- Everything except Ollama, the app window (pywebview), PDF reading (pypdf) and checking web certificates with the system's own store (truststore) is the Python standard library.

## Run from source

```bash
python3 app/server.py          # the app in its own window (needs `pip install pywebview pypdf truststore`; else it uses your browser)
python3 app/server.py --browser                     # in your web browser instead
python3 chat.py "How long is fridge food safe in a blackout?"   # terminal; --model NAME picks a model
```

The library is looked up at `$SURVIVAL_LLM_LIBRARY`, then the folder picked in the app (`library_dir` in its
`settings.json`), then `~/Survival LLM Library`, then `library.noindex/` next to the code; a new one goes in the app's
settings folder (`Library.noindex` on a Mac, `%LOCALAPPDATA%\Survival LLM\Library` on Windows).
Without a built-in engine, the app uses an Ollama you have installed (`ollama serve`).

`python3 tests/run_all.py` checks memory and the handling of what models write (forget requests, notes about different
people, Sources lines), with a stand-in for the model: no Ollama or library needed. Run it after changing `memory.py` or
`core.py`, and `evals/memory_eval.py --step MODEL ...` to see how real models do.

## Try changes as the Mac app

```bash
bin/dev              # "Survival LLM Dev": the Mac app running the code in this folder (restarts it if it's open)
bin/dev --fresh      # the same, as a brand-new person sees it: no library, memory, files or settings
bin/dev --release    # build the Mac app exactly as it ships (packaging/build.sh mac) and run that build
bin/dev stop         # quit it; bin/dev reset deletes its settings, memory and files; bin/dev log follows its log
```

Survival LLM Dev is built once into `~/Applications` (`--rebuild` builds it again) with the same Python, pywebview and
Ollama as the real app, but its code is a link to this folder, so every start runs the code as it is then; Spotlight
opens it too. It keeps its own settings, memory and files in `~/Library/Application Support/Survival LLM Dev`, so an
installed Survival LLM is left alone, and it shares the library and the AI models. A Dev badge and the line at the
bottom of the window name the branch and commit it runs, and it never updates itself. Its log is
`~/Library/Logs/Survival LLM Dev.log`.

## Build the library

```bash
python3 -m venv .venv && .venv/bin/pip install libzim lxml trafilatura
python3 library/fetch_zims.py        # Kiwix ZIM sources (about 50 GB, temporary)
python3 library/fetch_manuals.py     # U.S. government, IFRC and WHO manuals
.venv/bin/python library/fetch_risk.py   # risk references (death-rate statistics, micromort articles)
curl -L -o library.noindex/raw/wikihowAll.csv \
  https://huggingface.co/datasets/Lajvi/wikihowAll/resolve/main/wikihowAll.csv   # wikiHow (620 MB)
.venv/bin/python library/build_library.py      # plain text + index in library.noindex/
```

`build_library.py` is incremental (finished sources are skipped) and `--rebuild KEY ...` redoes sources.
It needs `pdftotext` (poppler) for the PDF manuals.

**A default build is for your own use only:** it includes material that may not be shared (see SOURCES.md).
To build the shareable downloads:

```bash
LIBRARY_OUT=dist/library-full .venv/bin/python library/build_library.py --public
LIBRARY_OUT=dist/library-lite .venv/bin/python library/build_library.py --lite
python3 packaging/make_packs.py --base-url https://github.com/OWNER/survival-llm/releases/download/vX.Y.Z \
  lite=dist/library-lite full=dist/library-full   # parts for the release + library-packs.json for docs/
```

Packs carry a date (`--version`, default today); installed copies offer a pack with a newer date as an update.

## Package the apps

```bash
packaging/build.sh     # dist/Survival-LLM-mac.zip and dist/Survival-LLM-windows.zip (needs Xcode's command-line tools)
gh release create "v$(cat packaging/VERSION)" dist/Survival-LLM-mac.zip dist/Survival-LLM-windows.zip
python3 packaging/make_update.py "What's new" "..."   # writes docs/update.json; publish docs/ afterwards
```

Set the version in `packaging/VERSION` first. Installed copies read `docs/update.json` from the project's web page,
download the zip for their system, check its size and SHA-256, and replace themselves with it.

The Mac app bundles a portable Python, pywebview for its window, and Ollama. The Windows app bundles Python and
pywebview and downloads Ollama on first use (it is 1.6 GB with its graphics-card libraries).

## License

Code: MIT ([LICENSE](LICENSE)). Library content keeps the license of its source ([SOURCES.md](SOURCES.md)).

AI models make mistakes. Every answer shows its sources so you can check.
