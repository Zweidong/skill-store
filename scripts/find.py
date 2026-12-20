"""Search Skills Store locally or query public GitHub repositories."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def read(url):
    request = Request(url, headers={"User-Agent": "SkillStore/1.0 (+https://github.com/Zweidong/skill-store)"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def search(rows, terms):
    for row in sorted(rows, key=lambda r: -r["stars"]):
        def matches(text):
            return any(re.search(pattern, text.casefold()) for pattern in terms)

        paths = [p for p in row["paths"] if matches(p[:-8])]
        if matches(row["name"]) and row["sample"] not in paths:
            paths.append(row["sample"])
        if paths or matches(" ".join([row["repo"], row["summary"], *row["topics"]])):
            yield dict(repo=row["repo"], stars=row["stars"], matches=paths[:10],
                       summary=row["summary"][:160], candidates=row["count"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keywords", nargs="+")
    parser.add_argument("--site", default="https://skillstore.fyi")
    parser.add_argument("--github", action="store_true")
    parser.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()
    if args.github:
        query = urlencode(dict(q=" ".join(args.keywords) + " skills archived:false",
                               sort="stars", order="desc", per_page=30))
        data = read("https://api.github.com/search/repositories?" + query)
        results = [dict(repo=r["full_name"], stars=r["stargazers_count"],
                        summary=r["description"]) for r in data["items"]]
    else:
        base = args.site.rstrip("/")
        data = read(base + "/skills-index.json")
        print("Snapshot:", data["generatedAt"], file=sys.stderr)
        terms = []
        for word in args.keywords:
            word = word.strip().casefold()
            if not word:
                parser.error("empty keyword")
            pattern = re.escape(word).replace(r"\ ", r"[ _-]+")
            if word.isascii():
                pattern = r"(?<![a-z0-9])" + pattern + r"(?![a-z0-9])"
            terms.append(pattern)
        def load_part(i):
            part = read(f"{base}/index/{i}.json")
            if part["generatedAt"] != data["generatedAt"]:
                raise ValueError("mixed snapshots, retry after refresh")
            return part["repositories"]

        if not 1 <= data["parts"] <= 1000:
            raise ValueError("invalid part count")
        with ThreadPoolExecutor(5) as pool:
            rows = [r for part in pool.map(load_part, range(data["parts"])) for r in part]
        results = list(search(rows, terms))
    print(json.dumps(results[:args.limit], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"Search failed: {exc}")
