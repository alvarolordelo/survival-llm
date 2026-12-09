"""One-time, lossless separation of upstream results from this PC's results."""
import json
import shutil
from pathlib import Path

EVALS = Path(__file__).resolve().parent
ROOT = EVALS.parent
RESULTS = EVALS / 'results'
ARCHIVE = EVALS / 'archive' / 'upstream-mac'
MODELS = json.loads((EVALS / 'local_provenance.json').read_text(encoding='utf-8'))['local_models']
LOCAL = {m.replace(':', '_').replace('/', '_') + '.jsonl' for m in MODELS}
PARTIAL = 'qwen4-35b-a3b-exl3-2.67bpw-stock.jsonl'
UPSTREAM = {'gemma4.jsonl', 'granite4.2.jsonl', 'granite4.2_30b.jsonl', 'granite4.2_3b.jsonl', 'local-ai1.jsonl', 'local-ai2.jsonl', 'nemotron-3.5-lightning_30b-a3b-nvfp4.jsonl', 'qwen3.6.jsonl'}


def main():
    summary = RESULTS / 'summary.jsonl'
    rows = summary.read_text(encoding='utf-8').splitlines()
    local = [s for s in rows if json.loads(s)['model'] in MODELS]
    external = [s for s in rows if json.loads(s)['model'] not in MODELS]
    assert len(local) + len(external) == len(rows)
    assert {json.loads(s)['model'] for s in local if json.loads(s)['n'] == 22} == set(MODELS)
    assert LOCAL <= {p.name for p in RESULTS.glob('*.jsonl')}
    if ARCHIVE.exists():
        raise SystemExit('Archive already exists; refusing to overwrite it.')
    (ARCHIVE / 'results').mkdir(parents=True)
    (ARCHIVE / 'results' / 'summary.jsonl').write_text('\n'.join(external) + '\n', encoding='utf-8')
    for p in RESULTS.iterdir():
        if p.name in UPSTREAM or p.name.startswith('citations-') or p.name in {'memory', 'with-memory'}:
            shutil.move(str(p), str(ARCHIVE / 'results' / p.name))
    if (EVALS / 'judging').exists():
        shutil.move(str(EVALS / 'judging'), str(ARCHIVE / 'judging'))
    (EVALS / 'judging').mkdir(exist_ok=True)
    (EVALS / 'judging' / 'README.md').write_text('# Local judgments\nNo completed independent local verdicts yet. Do not reuse archived upstream scores.\n', encoding='utf-8')
    if (RESULTS / PARTIAL).exists():
        partial = EVALS / 'partial'
        partial.mkdir(exist_ok=True)
        shutil.move(str(RESULTS / PARTIAL), str(partial / PARTIAL))
    summary.write_text('\n'.join(local) + '\n', encoding='utf-8')
    readme = ROOT / 'README.md'
    content = readme.read_text(encoding='utf-8')
    start = content.index('## How the models did')
    end = content.index('## How it works', start)
    (ARCHIVE / 'BENCHMARK.md').write_text(content[start:end], encoding='utf-8')
    from contextlib import redirect_stdout
    from io import StringIO
    from local_ranking import main as ranking
    out = StringIO()
    with redirect_stdout(out):
        ranking()
    section = '''## Local benchmark — Windows / RTX 5060 Ti

Only complete runs on our own PC are ranked here. Upstream Mac results are archived separately and are not comparable as local speed measurements.

**Test platform:** Intel Xeon E5-2699 v3 (18 cores / 36 threads), NVIDIA RTX 5060 Ti 16 GB, 32 GB RAM, Windows 10 Pro. Context: 8,192 tokens; 22 original English questions; offline full library; memory disabled.

'''
    section += out.getvalue() + '\n'
    section += '''Fact coverage is a regex-based screening metric, not medical or safety accuracy. Independent local qualitative judgments are pending. Engine versions, sampling differences and reproducibility limits are documented in [local benchmark protocol](evals/LOCAL_WINDOWS_BENCHMARK.md) and [provenance](evals/local_provenance.json). The exact configuration was not logged uniformly for older local runs. No external run or incomplete run enters this ranking. Regenerate with `python evals/local_ranking.py`.

'''
    readme.write_text(content[:start] + section + content[end:], encoding='utf-8')
    print(f'Local summary rows: {len(local)}; upstream rows archived: {len(external)}; local complete models: {len(MODELS)}')


if __name__ == '__main__':
    main()
