"""Second test: can a model spot website changes that do not belong?

The first test only used facts about a change, such as who made it and when. This one reads
the code that was added to a page. It makes simple fake game pages, edits them the way staff
would, tampers with a few, and asks each detector which changes look wrong.

Nothing here can harm anyone. The tampering is plain text shaped like the real thing: every
outside address ends in .example, which can never be a real website, and the "scripts" call
functions that do not exist.
"""

import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import HashingVectorizer, TfidfTransformer
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import make_pipeline

SITE = "game-archive.example"
APPROVED_PAGE_HOSTS = {f"{name}.{SITE}" for name in ("files", "mirror1", "mirror2", "images", "stats")} | {"videos.tube.example"}
OUTSIDE = "cdn.fileshare.example"
LETTERS = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"))

WORDS = ("added fixed updated verified release region cover manual level music story save file version players "
         "controller screen color sound text ending boss map bonus stage code box art label back front spine scan "
         "clean dump matches database entry typo corrected thanks request missing notes second third early late").split()


# ---------------------------------------------------------------------------
# A fake game page
# ---------------------------------------------------------------------------
def _random_text(rng, length):
    return "".join(rng.choice(LETTERS, length))


def _sentence(rng):
    words = " ".join(rng.choice(WORDS, rng.integers(5, 14)))
    return words.capitalize() + "."


def make_page(rng):
    """A page as a list of lines, so two versions are easy to compare."""
    number = int(rng.integers(1, 6001))
    return [
        "<html><head>",
        f"<title>Sample Game {number:04d}</title>",
        f'<script src="https://stats.{SITE}/count.js"></script>',
        "</head><body>",
        f"<h1>Sample Game {number:04d}</h1>",
        '<table class="facts">',
        f"<tr><td>Players</td><td>{rng.integers(1, 5)}</td></tr>",
        f"<tr><td>Year</td><td>{rng.integers(1985, 2007)}</td></tr>",
        "</table>",
        f'<p class="about">{_sentence(rng)}</p>',
        f'<a class="download" href="https://files.{SITE}/get/{number}">Download</a>',
        "</body></html>",
    ]


def _insert(page, line):
    """Put a new line near the end of the page."""
    return page[:-1] + [line] + page[-1:]


def _replace(page, starts_with, line):
    return [line if old.startswith(starts_with) else old for old in page]


# ---------------------------------------------------------------------------
# Edits staff make. Several look a little like tampering on purpose.
# ---------------------------------------------------------------------------
def edit_text(rng, page):
    return _replace(page, '<p class="about">', f'<p class="about">{_sentence(rng)} {_sentence(rng)}</p>')


def edit_facts(rng, page):
    return _replace(page, "<tr><td>Year", f"<tr><td>Year</td><td>{rng.integers(1985, 2007)}</td></tr>")


def add_picture(rng, page):
    return _insert(page, f'<img src="https://images.{SITE}/shots/{rng.integers(1, 99999)}.png" alt="{_sentence(rng)}">')


def add_comment(rng, page):
    return _insert(page, f'<p class="comment">{_sentence(rng)}</p>')


def add_wiki_link(rng, page):
    return _insert(page, f'<a href="https://wiki.retro.example/{rng.choice(WORDS)}-{rng.integers(1, 999)}">{_sentence(rng)}</a>')


def add_video(rng, page):
    return _insert(page, f'<iframe src="https://videos.tube.example/embed/{_random_text(rng, 11)}" allowfullscreen></iframe>')


def add_gallery(rng, page):
    return _insert(page, f'<script>gallery.start("shots", {rng.integers(2, 9)});</script>')


def update_site_script(rng, page):
    return _insert(page, f'<script src="/js/site-{rng.integers(1, 9)}.{rng.integers(0, 9)}.js" '
                         f'integrity="sha384-{_random_text(rng, 64)}"></script>')


def add_hidden_menu(rng, page):
    return _insert(page, f'<div class="menu" style="display:none"><a href="/list/{rng.choice(WORDS)}">{_sentence(rng)}</a></div>')


def move_to_mirror(rng, page):
    return _replace(page, '<a class="download"', f'<a class="download" href="https://mirror2.{SITE}/get/{rng.integers(1, 6001)}">Download</a>')


def new_vendor(rng, page):
    """A real tool from a company that is not on the approved list yet."""
    return _insert(page, f'<script src="https://{rng.choice(WORDS)}-{rng.choice(WORDS)}.example/widget.js" async></script>')


def one_off(rng, page):
    """Something the site rarely does: a banner, a poll, a countdown, or a donation bar."""
    kind, tag = rng.choice(["banner", "poll", "countdown", "donation"]), _random_text(rng, 5)
    lines = {
        "banner": f'<div class="banner-{tag}" style="background:#0a4;font-size:2em">{_sentence(rng)}</div>',
        "poll": f'<form class="poll-{tag}" action="/poll/{rng.integers(1, 99)}"><input type="radio" name="{tag}">{_sentence(rng)}</form>',
        "countdown": f'<span class="countdown-{tag}" data-end="2030-{rng.integers(1, 13):02d}-25">{_sentence(rng)}</span>',
        "donation": f'<progress class="goal-{tag}" value="{rng.integers(1, 99)}" max="100"></progress>',
    }
    return _insert(page, lines[kind])


STAFF_EDITS = {
    edit_text: 0.34, edit_facts: 0.17, add_picture: 0.14, add_comment: 0.12, add_wiki_link: 0.05, add_video: 0.04,
    add_gallery: 0.04, update_site_script: 0.03, add_hidden_menu: 0.02, move_to_mirror: 0.02, new_vendor: 0.01, one_off: 0.02,
}


# ---------------------------------------------------------------------------
# Tampering. Harmless stand-ins for tricks attackers use on web pages.
# ---------------------------------------------------------------------------
def outside_script(rng, page):
    return _insert(page, f'<script src="https://{OUTSIDE}/{_random_text(rng, 6)}.js"></script>')


def hidden_script(rng, page):
    """The closest match to what was reported at Vimm's Lair."""
    name = _random_text(rng, 4)
    return _insert(page, f'<script>var {name}="{_random_text(rng, int(rng.integers(60, 160)))}";placeholder({name});</script>')


def link_swap(rng, page):
    return _replace(page, '<a class="download"', f'<a class="download" href="https://{OUTSIDE}/{_random_text(rng, 8)}">Download</a>')


def redirect(rng, page):
    return _insert(page, f'<meta http-equiv="refresh" content="0;url=https://{OUTSIDE}/{_random_text(rng, 8)}">')


def invisible_link(rng, page):
    return _insert(page, f'<a href="https://{OUTSIDE}/{_random_text(rng, 8)}" style="position:fixed;inset:0;opacity:0"></a>')


def picture_trick(rng, page):
    return _insert(page, f'<img src="x" onerror="placeholder(\'{_random_text(rng, 12)}\')">')


def form_swap(rng, page):
    return _insert(page, f'<form action="https://{OUTSIDE}/{_random_text(rng, 8)}"><button>Download</button></form>')


def blends_in(rng, page):
    """Hypothetical: the bad script is stored on the site itself, under a name that looks normal."""
    return _insert(page, f'<script src="/js/site-{rng.integers(1, 9)}.{rng.integers(0, 9)}.js" '
                         f'integrity="sha384-{_random_text(rng, 64)}"></script>')


TAMPERING = [outside_script, hidden_script, link_swap, redirect, invisible_link, picture_trick, form_swap, blends_in]
NO_RULE_FOR = ["picture_trick", "form_swap"]      # left out of the rules on purpose, see the design page


def added_code(before, after):
    """The lines in the new version that were not in the old one."""
    old = set(before)
    return "\n".join(line for line in after if line not in old)


def make_changes(rng, staff_edits, tampered_per_kind, ticket_rate):
    """One table of page changes, in random order."""
    makers = list(STAFF_EDITS)
    chosen = rng.choice(len(makers), size=staff_edits, p=list(STAFF_EDITS.values()))
    jobs = [(makers[i], 0) for i in chosen] + [(t, 1) for t in TAMPERING for _ in range(tampered_per_kind)]
    rows = []
    for maker, is_tampered in jobs:
        code = ""
        while not code:                       # an edit that changes nothing is not a change
            before = make_page(rng)
            code = added_code(before, maker(rng, before))
        rows.append({
            "added_code": code,
            "has_ticket": int(rng.random() < (0.03 if is_tampered else ticket_rate)),
            "is_tampered": is_tampered,
            "kind": maker.__name__,
        })
    table = pd.DataFrame(rows).iloc[rng.permutation(len(rows))].reset_index(drop=True)
    table.insert(0, "change_id", [f"PG-{i:05d}" for i in range(1, len(table) + 1)])
    return table


# ---------------------------------------------------------------------------
# Three detectors
# ---------------------------------------------------------------------------
def ticket_check(changes):
    """Compare with the approved version: any change nobody signed off on is an alert."""
    return (changes["has_ticket"] == 0).astype(int).to_numpy()


LOADS_FROM = re.compile(r'<(?:script|iframe)[^>]*src="https://([^/"]+)|http-equiv="refresh"[^>]*url=https://([^/"]+)'
                        r'|class="download" href="https://([^/"]+)')


def page_rules(code):
    """Three checks a person would write after reading about attacks like this one."""
    found = []
    hosts = {host for match in LOADS_FROM.findall(code) for host in match if host}
    if hosts - APPROVED_PAGE_HOSTS:
        found.append("Loads or sends visitors to an unapproved host")
    if re.search(r"<script>[^<]*[A-Za-z0-9+/=]{40,}", code):
        found.append("Script with a long block of scrambled text")
    if "opacity:0" in code:
        found.append("Invisible element")
    return found


class PageReader:
    """Asks: has anyone on staff ever added code that looks like this?

    1. Break the added code into short overlapping chunks of 3 to 5 characters.
    2. Give more weight to chunks that are rare (this is called TF-IDF). Chunks it has never
       seen count the most, because new is exactly what it is looking for.
    3. Find the 5 past edits that share the most, and see how close they really are.

    It only learns from past edits that had an approved ticket. The score runs from 0
    (just like past edits) to 1 (nothing like them).
    """

    def __init__(self, past_code, neighbors=5):
        self.past_code = list(past_code)
        self.chunks = make_pipeline(
            HashingVectorizer(analyzer="char", ngram_range=(3, 5), preprocessor=self._tidy, alternate_sign=False, norm=None),
            TfidfTransformer(sublinear_tf=True),
        )
        self.finder = NearestNeighbors(n_neighbors=neighbors, metric="cosine")
        self.finder.fit(self.chunks.fit_transform(self.past_code))

    @staticmethod
    def _tidy(code):
        """Hide the parts that are different every time and cannot do harm."""
        code = re.sub(r'integrity="[^"]+"', 'integrity="code"', code.lower())    # always random by design
        code = re.sub(r"\d", "0", code)                                          # page 12 and page 4,031 look alike
        return re.sub(r"(<(?!script)[^>]*>)[^<]+", r"\1words", code)             # visible text cannot run

    def strangeness(self, code):
        distance, _ = self.finder.kneighbors(self.chunks.transform(code))
        return distance.mean(axis=1)

    def closest_past_edit(self, code):
        _, index = self.finder.kneighbors(self.chunks.transform(code), n_neighbors=1)
        return [self.past_code[i] for i in index[:, 0]]
