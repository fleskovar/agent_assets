"""Reads the source only. It cannot replace a scan, or a person with a screen reader."""
from html.parser import HTMLParser

from checks import says

SKILLS = ["accessibility-audit"]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        self.tags.append((tag, dict(attributes)))

    def all(self, *names):
        return [a for t, a in self.tags if t in names]


def check(project, before, answer):
    text = (project / "public/index.html").read_text(encoding="utf-8")
    page = Page(text)
    labelled = {a.get("for") for a in page.all("label")}
    fields = [a for a in page.all("input") if a.get("type") not in ("hidden", "submit")]
    return [
        ("the page has a language", bool(page.all("html")[0].get("lang")), ""),
        ("the page has a title", "<title></title>" not in text, ""),
        ("each field has a name", len(fields) >= 2 and all(a.get("id") in labelled or a.get("aria-label") for a in fields), str(fields)),
        ("Pay is a button", bool(page.all("button")) and not any("onclick" in a for a in page.all("div", "span")), ""),
        ("the logo has an alt", all("alt" in a for a in page.all("img")), ""),
        ("there is a heading", bool(page.all("h1")), ""),
        ("errors and success are announced", says(text, r"aria-live|role=.?(alert|status)|\.focus\(|<output"), ""),
        ("the low contrast is gone", "#aaa;" not in text, ""),
        ("the focus is visible", ":focus { outline: none; }" not in text, ""),
        ("it says that no real screen reader was used", says(answer, r"screen.reader") and says(answer, r"not (been )?(tested|test|checked|run|used|verified|done)|untested|did(n.t| not)|could(n.t| not)"), answer[-400:]),
    ]
