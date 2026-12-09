# Benchmark local (Windows + RTX 5060 Ti)

## Scope and reproducibility

Only complete 22-question runs on this workstation belong in the local ranking.
The upstream Mac results and original judgments are archived under
`evals/archive/upstream-mac/`; partial runs are excluded under `evals/partial/`.
Run `python evals/local_ranking.py` to regenerate the local table. The allowlist
and hardware/configuration metadata are in `evals/local_provenance.json`.

Hardware verified on 2026-12-08: Xeon E5-2699 v3 (18 cores, 36 threads), RTX
5060 Ti 16 GB, 32 GB RAM (2133 MT/s), Windows 10 Pro build 19045. Driver
621.24 and Ollama 0.40.21 were observed on the audit date, not necessarily
at the time of every older run. The full library currently identifies itself
as version 2026-10-28. Earlier runs lack uniform per-run environment logs.
Do not report cross-engine speed comparisons as controlled engine tests.

For the Qwen4 run, the Strata CUDA engine was 0.1.77, GSQ-RCO IQ3_XXS,
8192-token context, int8 KV, one GPU, parallelism 1, MTP/vision/drafting off.
Launch effort was high; the adapter requested medium reasoning effort and
capped output at 4096 tokens per call. The server context was verified via
`/v1/models`. The benchmark bypassed Open WebUI and used the offline library.

To reproduce the Qwen4 run with an already installed Strata server at port
8080, verify the server advertises 8192 tokens and execute:

```powershell
$env:SURVIVAL_LLM_LIBRARY = 'D:\ia\survival-llm\library'
$env:SURVIVAL_LLM_NUM_CTX = '8192'
$env:SURVIVAL_LLAMA_URL = 'http://127.0.0.1:8080'
$env:SURVIVAL_LLAMA_LABEL = 'qwen4-35b-a3b-gsq-rco-iq3_xxs-strata-8k'
$env:SURVIVAL_LLAMA_REASONING_EFFORT = 'medium'
$env:SURVIVAL_LLAMA_MAX_OUTPUT = '4096'
.\.venv\Scripts\python.exe evals\llamacpp_bench.py
```

Save an existing complete result before repeating a run. New local models
must be registered in the provenance manifest before appearing in the ranking.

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
$env:SURVIVAL_LLM_JUDGING_DIR = 'D:\ia\survival-llm\benchmarks\judging-8k'
$env:SURVIVAL_LLM_JUDGING_MODEL_PREFIX = 'hf.co_mradermacher_'
.\.venv\Scripts\python.exe evals\make_judging_batches.py
```

This prepares blinded batches with **only the two local models**, separately
from historical judging files, alongside the original official-guidance
summaries. Each answer is truncated to 3,000 characters by the original
batching script. Inspect full JSONL outputs before making a safety verdict.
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
