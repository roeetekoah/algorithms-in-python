"""Build a four-page index and run two queries offline."""
from pathlib import Path
from tempfile import TemporaryDirectory

from crawl import crawl
from page_rank import page_rank
from words_dict import words_dict
from search import Query


def main():
    pages = {
        "Atlas": (5, 1, ["Tides", "Orbit"]),
        "Tides": (2, 4, ["Orbit"]),
        "Orbit": (6, 0, ["Lens", "Atlas"]),
        "Lens": (1, 2, ["Atlas", "Orbit"]),
    }
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        url = base.as_uri() + "/"
        index = base / "index.txt"
        index.write_text("\n".join(name + ".html" for name in pages), encoding="utf-8")
        for name, (moon, light, links) in pages.items():
            text = "moon " * moon + "light " * light
            refs = "".join(f'<a href="{link}.html">{link}</a>' for link in links)
            (base / f"{name}.html").write_text(f"<p>{text}{refs}</p>", encoding="utf-8")
        graph, ranks, words = [base / f"{name}.json" for name in ("graph", "ranks", "words")]
        crawl(url, index, graph)
        page_rank(9, graph, ranks)
        words_dict(url, index, words)
        one = Query("moon", ranks, words, 4).scores
        both = Query("moon light", ranks, words, 4).scores
        print("moon:", list(one))
        print("moon light:", list(both))
        assert next(iter(one)) == "Orbit.html"
        assert set(both) == set(one) - {"Orbit.html"}
        assert not Query("planet", ranks, words, 4).scores


if __name__ == "__main__":
    main()
