"""Install an official Survival LLM library pack for local benchmarks.

Uses the application's own resumable downloader, SHA-256 verification and
unpacker. It does not download Ollama or any AI models.

Example (Windows):
  python evals/install_library.py full D:\\ia\\survival-llm\\library
"""

import json
import os
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in {"full", "lite"}:
        raise SystemExit("Usage: python evals/install_library.py {full|lite} ABSOLUTE_LIBRARY_DIR")

    pack_id, requested = sys.argv[1], Path(sys.argv[2])
    if not requested.is_absolute():
        raise SystemExit("The library destination must be an absolute path.")
    destination = requested.resolve()

    os.environ["SURVIVAL_LLM_LIBRARY"] = str(destination)
    os.environ.setdefault("SURVIVAL_LLM_APP_DIR", str(destination.parent / "app"))
    sys.path.insert(0, str(ROOT))

    from app import server
    from library.search import Library

    with (ROOT / "docs" / "library-packs.json").open(encoding="utf-8") as f:
        packs = json.load(f)["packs"]
    server.manifest["packs"] = packs
    pack = next(p for p in packs if p["id"] == pack_id)
    if (destination / "index.sqlite").exists():
        try:
            lib = Library(str(destination / "index.sqlite"))
            try:
                docs, sources = lib.stats()
            finally:
                lib.db.close()
            print(f"Library already installed: {docs:,} documents, {sources} sources.", flush=True)
            return
        except Exception as exc:
            raise SystemExit(f"Existing library needs inspection before replacement: {exc}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    print(f"Installing {pack['label']}", flush=True)
    print(f"Destination: {destination}", flush=True)
    print("Downloads are resumable and checked with published SHA-256 hashes.", flush=True)
    key = f"library:{pack_id}"
    if not server.start_job(key, pack["label"], server.library_worker, pack_id):
        raise SystemExit("An installation is already running.")
    previous = None
    while True:
        with server.dl_lock:
            current = server.downloads[key].copy()
        now = (current["status"], current["completed"] // (100 * 1024 * 1024))
        if now != previous:
            completed = current["completed"] / 1e9
            total = current["total"] / 1e9
            speed = current["rate"] / 1e6
            print(f"{current['status']}: {completed:.2f}/{total:.2f} GB ({speed:.1f} MB/s)", flush=True)
            previous = now
        if current["status"] in ("done", "error", "cancelled"):
            break
        time.sleep(3)
    if current["status"] != "done":
        raise SystemExit(f"Install {current['status']}: {current.get('error')}")

    lib = Library(str(destination / "index.sqlite"))
    try:
        docs, sources = lib.stats()
        results = lib.search("food storage power outage", limit=3)
    finally:
        lib.db.close()
    print(f"VALIDATED: {docs:,} documents; {sources} sources; search hits={len(results)}", flush=True)
    if docs == 0 or not results:
        raise SystemExit("Library index exists, but search verification did not pass.")


if __name__ == "__main__":
    main()
