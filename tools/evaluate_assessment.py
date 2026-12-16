"""Replay only saved envelopes or explicit synthetic fixtures, locally. Print aggregate counts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import sys
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]


def envelopes(paths):
    # Read members directly. Do not extract, write to assessments or include identifiers in output.
    for path in paths:
        if path.is_dir():
            yield from envelopes(sorted(path.rglob("ai_input.json")))
        elif path.suffix.lower() == ".zip":
            with ZipFile(path) as archive:
                for entry in sorted(archive.namelist()):
                    if Path(entry).name == "ai_input.json":
                        yield json.loads(archive.read(entry))
        else:
            yield json.loads(path.read_bytes())


def evaluate(items, analyzer, repeats):
    from ai_core.input import validate_ai_input
    from processing.validate_ai_output import validate_ai_output
    counts, elapsed, seen = Counter(), [], set()
    for payload, expected in items:
        try:
            validate_ai_input(payload, require_context=True)
        except Exception:
            counts["invalid_source"] += 1
            continue
        evidence = payload["evidence"]
        key = evidence["assessment_id"]
        if expected is None and key in seen:
            counts["duplicates"] += 1
            continue
        seen.add(key)
        if not evidence.get("advertised_security"):
            counts["view_only"] += 1
            continue
        outputs = []
        for _ in range(repeats):
            start = time.perf_counter()
            try:
                result = analyzer.analyze(**payload)
                validate_ai_output(result, **payload)
            except Exception as error:
                counts["error_" + type(error).__name__] += 1
                break
            elapsed.append(time.perf_counter() - start)
            outputs.append(result)
        if outputs:
            first = outputs[0]
            counts[first["overall_risk"]] += 1
            counts[first["synthesis_mode"]] += 1
            if expected is not None:
                actual = first["configuration"], first["decision"]["scenario"], first["overall_risk"]
                counts["matches_fixture" if actual == expected else "differs_from_fixture"] += 1
            if repeats > 1 and len(outputs) == repeats:
                counts["identical" if all(o == first for o in outputs) else "varied"] += 1
    stats = dict(counts=counts, valid_calls=len(elapsed))
    if elapsed:
        stats.update(mean_s=round(statistics.mean(elapsed), 3), median_s=round(statistics.median(elapsed), 3))
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="*", type=Path)
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--repeat", type=int, default=1)
    args = parser.parse_args()
    if args.repeat < 1 or bool(args.sources) == args.synthetic:
        parser.error("Choose either saved inputs or --synthetic and a positive repeat count.")
    if args.synthetic:
        from tests.test_scoped_assessment import EXPECT, fixture
        items = ((fixture(case), expected) for case, expected in EXPECT.items())
    else:
        items = ((item, None) for item in envelopes(args.sources))
    from ai_core.providers.local_qwen import LocalQwenAnalyzer
    analyzer = LocalQwenAnalyzer.from_environment()
    start = time.perf_counter()
    analyzer._load()
    seconds = time.perf_counter() - start
    result = evaluate(items, analyzer, args.repeat)
    print(json.dumps(dict(source="synthetic" if args.synthetic else "saved", load_s=round(seconds, 3), **result), indent=2))
    if any(k.startswith("error_") or k == "differs_from_fixture" for k in result["counts"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
