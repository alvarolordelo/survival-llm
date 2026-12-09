"""Render only complete, explicitly registered local benchmark runs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    provenance = json.loads((ROOT / 'local_provenance.json').read_text(encoding='utf-8'))
    allowed = provenance['local_models']
    latest = {}
    for line in (ROOT / 'results/summary.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        model = row['model']
        if model not in allowed or row.get('n') != 22 or row.get('memory', False):
            continue
        path = ROOT / 'results' / (model.replace(':', '_').replace('/', '_') + '.jsonl')
        if not path.exists():
            continue
        answers = [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines()]
        if len(answers) == 22 and len({a['q'] for a in answers}) == 22:
            latest[model] = row
    print('| Model | Engine | Fact coverage | Full matches | Relevant sources | Tokens/s | Seconds/answer |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for model, r in sorted(latest.items(), key=lambda p: -p[1]['facts']):
        print(f"| {model} | {allowed[model]['engine']} | {r['facts']:.1%} | {r['all_facts']}/22 | {r['relevant']}/22 | {r['tok_s']:.1f} | {r['avg_secs']:.1f} |")


if __name__ == '__main__':
    main()
