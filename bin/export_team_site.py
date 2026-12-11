#!/usr/bin/env python3
"""Export the ECE 484 project page as a standalone static site for the team repository.

The page is built by Jekyll at _site/project/ece484site/index.html. This script copies it to
<team repo>/site/, swaps the personal header and footer for team ones, points every asset at
site/static/ and copies the assets the page uses. GitHub Actions in the team repository then
publishes site/ as it is.

    # _projects/ece484site.html has `published: false` on the personal site: set it to true,
    # build, export, then set it back.
    bundle exec jekyll build        # or keep `jekyll serve` running
    python3 bin/export_team_site.py ~/Desktop/fa26_ece484_final_project_site_team_ZJUI_Meta
"""

import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BUILT = REPO / "_site" / "project" / "ece484site" / "index.html"
ASSETS = REPO / "assets" / "project" / "crazyflie"
TEAM_URL = "https://safeautonomy-illinois-students.github.io/fa26_ece484_final_project_site_team_ZJUI_Meta/"
CODE_URL = "https://github.com/safeautonomy-illinois-students/fa26_ece484_final_project_code_team_ZJUI_Meta"
COURSE_URL = "https://safeautonomy-illinois.github.io/ece484-site/fall-2026/projects/quadrotor/"


def main(team_repo: str) -> None:
    out = Path(team_repo).expanduser() / "site"
    static = out / "static"
    html = BUILT.read_text()

    # header: team name, theme toggle kept, links to the code and the course page
    head_start, head_end = html.index('<header class="site-header">'), html.index("</header>") + len("</header>")
    header = html[head_start:head_end]
    toggle = header[header.index('<button id="light-toggle"'):header.index("</button>") + len("</button>")]
    team_header = f'''<header class="site-header">
  <nav class="site-nav">
    <div class="site-logo">
      <a href="./">ECE 484 &middot; Team ZJUI Meta</a>
      {toggle}
    </div>
  </nav>
</header>'''
    html = html[:head_start] + team_header + html[head_end:]

    # footer: team instead of the personal site
    html = re.sub(r"<span>&copy; (\d{4}) [^<]*</span>\s*&middot;\s*<span>Powered by <a [^>]*>Jekyll</a></span>",
                  r"<span>&copy; \1 Team ZJUI Meta, ECE 484, UIUC</span>", html)

    # the "Team Site" button would point at this very page: link the code instead
    html = re.sub(r'<a class="pj-btn" href="' + re.escape(TEAM_URL) + r'"[^>]*><i class="fa-solid fa-globe"></i><span>Team Site</span></a>',
                  f'<a class="pj-btn" href="{CODE_URL}" target="_blank" rel="noopener"><i class="fa-brands fa-github"></i><span>Code</span></a>',
                  html)

    # title and link previews
    html = re.sub(r"<title>(.*?) \| [^<]*</title>", r"<title>\1 | ECE 484 Team ZJUI Meta</title>", html, count=1)
    html = html.replace('content="Hanbin Zheng"', 'content="Team ZJUI Meta"')
    html = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r"\g<1>" + TEAM_URL + r"\2", html)
    html = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r"\g<1>" + TEAM_URL + r"\2", html)
    html = re.sub(r'(<meta property="og:image" content=")[^"]*/assets/project/crazyflie/([^"]*)(")',
                  r"\g<1>" + TEAM_URL + r"static/\2\3", html)

    # assets: one flat static/ folder next to index.html
    # The author link points at the personal site's root, which is a 404 on the team site
    html = html.replace('<a href="/">Hanbin Zheng</a>', '<a href="https://hanbinzheng.github.io/">Hanbin Zheng</a>')
    html = html.replace("/assets/project/crazyflie/", "static/")
    html = html.replace("/assets/project/project.css", "static/project.css")
    html = html.replace("/assets/blog/header.css", "static/header.css")
    if re.search(r'(href|src)="/assets/', html):
        raise SystemExit("an asset path was left pointing at the personal site")

    if out.exists():
        shutil.rmtree(out)
    static.mkdir(parents=True)
    used = [f for f in sorted(ASSETS.iterdir()) if f.is_file() and f.name in html]
    for f in used:
        shutil.copy2(f, static / f.name)
    shutil.copy2(REPO / "assets" / "project" / "project.css", static / "project.css")
    shutil.copy2(REPO / "assets" / "blog" / "header.css", static / "header.css")
    (out / "index.html").write_text(html)
    (out / ".nojekyll").write_text("")
    print(f"wrote {out / 'index.html'} and {len(used) + 2} files in {static}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/Desktop/fa26_ece484_final_project_site_team_ZJUI_Meta")
