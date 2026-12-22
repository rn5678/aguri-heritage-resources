"""Keep the Bengali reader navigable without inventing a subject index."""
from html import unescape
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "content/book-readers/bn"
FRONT = ["foreword.html", "dedication.html", "in-my-own-words.html"]
PDF = "../../assets/documents/durgagram-datta-family-bengali.pdf"


def links(markup):
    return [(path, unescape(text)) for path, text in
            re.findall(r'<a[^>]* href="([^"]+)"[^>]*>([^<]*)</a>', markup)]


def expected_headings():
    names = FRONT + sorted(path.name for path in BOOK.glob("[0-9][0-9]-*.html"))
    sections = []
    for name in names:
        page = (BOOK / name).read_text(encoding="utf-8")
        headings = [
            (anchor, unescape(label.replace("<br>", " ")))
            for _, anchor, label in re.findall(
                r'<(h[123]) id="(p\d+)">(.*?)</\1>', page, flags=re.S
            )
        ]
        if not headings:
            raise AssertionError(f"No original headings in {name}")
        sections.append((name, headings))
    return sections


class BengaliBookNavigationTests(unittest.TestCase):
    def test_contents_matches_manuscript_headings_and_order(self):
        page = (BOOK / "index.html").read_text(encoding="utf-8")
        nav = re.search(r'<nav class="contents" id="contents".*?</nav>', page, re.S).group()
        contents = links(nav)
        self.assertEqual(len(contents), 27)
        self.assertEqual(contents, [(name, headings[0][1])
                                   for name, headings in expected_headings()])
        self.assertIn(("dedication.html", "¥ উৎসর্গ ¥"), contents)
        self.assertEqual(contents[-1][1], "দত্ত বংশ লতিকা")
        self.assertEqual(links(page.split('<main id="main">', 1)[1])[0][0], PDF)

    def test_heading_locator_links_only_to_actual_headings(self):
        page = (BOOK / "subject-index.html").read_text(encoding="utf-8")
        main = page.split('<main id="main">', 1)[1].split("</main>", 1)[0]
        self.assertIn("মূল বইয়ে আলাদা বিষয়-নির্ঘণ্ট নেই", main)
        self.assertNotIn("অষ্টম ও খাজনা", main)
        self.assertNotIn("index-search.js", page)
        self.assertEqual(links(main), [("index.html#contents", "সূচিপত্র")] + [
            (name + "#" + anchor, label)
            for name, headings in expected_headings()
            for anchor, label in headings
        ])
        self.assertIn("■ জাতির উৎপত্তি ও প্রাচীনত্ব ■", main)

    def test_bengali_review_offers_original_pdf_first(self):
        page = (ROOT / "content/bn/durgagram-datta-book-review.html").read_text(encoding="utf-8")
        block = page.split('id="book-pdfs"', 1)[1].split("<h2 ", 1)[0]
        self.assertEqual(links(block)[:2], [
            ("../assets/documents/durgagram-datta-family-bengali.pdf", "বাংলা মূল বই (পিডিএফ)"),
            ("durgagram-datta-book/index.html", "অনলাইনে পড়ুন"),
        ])


if __name__ == "__main__":
    unittest.main()
