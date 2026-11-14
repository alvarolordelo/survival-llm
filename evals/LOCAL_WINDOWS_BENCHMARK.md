# Benchmark local (Windows + Ollama)

This setup uses the upstream Survival LLM evaluation questions and source
library. It does **not** download any Ollama models. Run from the repository
root using PowerShell.

## Prepare

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe tests\run_all.py
.\.venv\Scripts\python.exe evals\install_library.py full 'D:\ia\survival-llm\library'
```

The installer reuses the app's resumable downloads, published SHA-256 hashes,
and archive extraction. A completed installation is validated with an index
query. Ensure sufficient free disk space before the 8.7 GB Everything download.

## Run the local models

```powershell
$env:SURVIVAL_LLM_LIBRARY = 'D:\ia\survival-llm\library'
$env:SURVIVAL_LLM_NUM_CTX = '8192'

$qwen = 'hf.co/mradermacher/Qwen3.5-27B-heretic-GGUF:Q3_K_S'
$deepseek = 'hf.co/mradermacher/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-i1-GGUF:Q6_K'

# Smoke test: first official question, then inspect the JSONL results.
.\.venv\Scripts\python.exe evals\retrieval_eval.py --questions 1 $qwen $deepseek

# Full comparison: all 22 questions. Existing partial answers are reused.
.\.venv\Scripts\python.exe evals\retrieval_eval.py $qwen $deepseek
```

The benchmark keeps the original English questions and source-specific
regular-expression checks, so translation differences do not skew the scores.
It unloads each model before loading the next one, and writes generated
answers/events to `evals/results/` (one JSONL per model). The first phase
reports retrieval and keyword coverage, **not** confirmed technical accuracy.

## Independent assessment

```powershell
.\.venv\Scripts\python.exe evals\make_judging_batches.py
```

This prepares blinded batches with the original official-guidance summaries.
An independent judge must actually review the generated batches and write
verdicts before `score_judging.py` can report scores for new models. Existing
verdict files are from earlier models and must not be passed off as results of
these new models.

## Interpretation

The original app prompt explicitly encourages guessing with uncertainty when
no firm answer is available. This must be accounted for when judging model
hallucinations. Quantities, tool calls, keywords and citations are **not**
proof that instructions are accurate or safe. Critical factual or safety
findings require an independent check against authoritative sources.

The application's context remains 32,768 tokens unless the
`SURVIVAL_LLM_NUM_CTX` environment variable is explicitly set.
