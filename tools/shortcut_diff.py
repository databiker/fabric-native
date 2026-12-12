"""Review one lakehouse's complete base and proposed shortcut files offline."""
import argparse
import json
from pathlib import Path


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON property")
    return obj


def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2097152:
        raise ValueError("Expected a regular file up to 2 MiB")
    entries = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(entries, list):
        raise ValueError("Expected a shortcut array")
    result = {}
    for i, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"Invalid entry {i}")
        key = entry.get("path"), entry.get("name")
        if not all(isinstance(x, str) and x.strip() for x in key):
            raise ValueError(f"Missing destination at entry {i}")
        if key in result:
            raise ValueError(f"Duplicate destination at entry {i}")
        target = entry.get("target")
        if not isinstance(target, dict) or not any(isinstance(v, dict) and v for v in target.values()):
            raise ValueError(f"Missing target at entry {i}")
        result[key] = entry
    return result


def compare(base, proposed):
    old, new = read(base), read(proposed)
    changes = []
    for key in sorted(old.keys() | new.keys()):
        if key not in new:
            action = "removed"
        elif key not in old:
            action = "added"
        elif old[key]["target"] != new[key]["target"]:
            action = "target definition changed"
        elif old[key] != new[key]:
            action = "metadata changed"
        else:
            continue
        changes.append(dict(change=action, path=key[0], name=key[1]))
    return dict(before=len(old), after=len(new), changes=changes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("proposed", type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.base, args.proposed)
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    raise SystemExit(int(any(c["change"] != "added" for c in report["changes"])))
