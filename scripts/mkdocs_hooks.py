"""MkDocs hook: point links that leave docs/ (code, results, the root README) at GitHub.

The docs are written to work on GitHub, where ``../outputs/x.json`` is a valid relative link.
The site only contains docs/, so those links are rewritten to the file on the main branch.
"""

import re

REPO = "https://github.com/VirusHacks/parkinson-disease/blob/main/"
_OUTSIDE = re.compile(r"\]\(\.\./([^)\s]+)\)")


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri.count("/"):  # pages are top-level in docs/
        return markdown
    return _OUTSIDE.sub(lambda m: f"]({REPO}{m.group(1)})", markdown)
