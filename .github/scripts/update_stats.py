"""Auto-update live GitHub stats inside assets/arcade-board.svg and README.md."""
from __future__ import annotations

import html
import json
import os
import re
import textwrap
import urllib.request

USERNAME = "basduy05"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BOARD_PATH = os.path.join(ROOT, "assets", "arcade-board.svg")
STATS_PATH = os.path.join(ROOT, "assets", "stats-arcade.svg")
README_PATH = os.path.join(ROOT, "README.md")


def fetch(url: str, headers: dict[str, str] | None = None) -> str:
    hdrs = {"User-Agent": "Mozilla/5.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    return urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")


def shorten_lang(name: str) -> str:
    if name == "Jupyter Notebook":
        return "Jupyter"
    if len(name) > 10:
        return name[:9] + "."
    return name


def render_stats_block(
    stars: str,
    commits: str,
    prs: str,
    repos: str,
    contribs: str,
    rank: str,
    total_contrib: str,
    curr_streak: str,
    longest_streak: str,
    langs: list[tuple[str, float]],
    quote_text: str,
    quote_author: str,
) -> str:
    lang_rows = []
    y = 248
    for name, pct in langs[:5]:
        bar_w = max(8, min(206, round(pct / 100.0 * 210 + (10 if pct < 15 else 0))))
        if pct >= 50:
            bar_w = max(110, min(206, round(pct / 100.0 * 210 + 80)))
        # Clean proportional bar with readable minimum width
        bar_w = max(12, min(206, round(pct / 100.0 * 206)))
        lang_rows.append(
            f'  <text x="24" y="{y}" class="bd" fill="#0A0A0A" font-size="11.5" font-weight="800">{html.escape(shorten_lang(name))}</text>\n'
            f'  <rect x="100" y="{y - 9}" width="210" height="11" rx="3" fill="#0A0A0A"/>\n'
            f'  <rect x="102" y="{y - 7}" width="{bar_w}" height="7" rx="2" fill="#FFE500"/>\n'
            f'  <text x="356" y="{y}" class="hd" fill="#0A0A0A" font-size="15.5" font-weight="800" text-anchor="end">{pct:.1f}%</text>'
        )
        y += 22
    langs_svg = "\n".join(lang_rows)

    # Wrap quote cleanly into at most 2 lines inside the 492px wide card
    wrapped = textwrap.wrap(f"“{quote_text}”", width=40)
    if len(wrapped) > 2:
        wrapped = [wrapped[0], wrapped[1][:37].rstrip() + "…”"]
    line1 = html.escape(wrapped[0]) if wrapped else ""
    line2 = html.escape(wrapped[1]) if len(wrapped) > 1 else ""
    cur_x = 434 + min(390, max(120, len(wrapped[-1]) * 8 + 12)) if wrapped else 650
    cur_y = 275 if line2 else 251

    return f"""<!-- LIVE_STATS_START -->
  <!-- TOP LEFT: GITHUB STATS CARD (Cream + Yellow Accent + Rank Ring) -->
  <rect x="12" y="12" width="432" height="168" rx="16" fill="#0A0A0A"/>
  <rect x="6" y="6" width="432" height="168" rx="16" fill="#FFFDF5" stroke="#0A0A0A" stroke-width="3"/>
  <g clip-path="url(#cs1)">
    <rect x="-16" y="-16" width="476" height="210" fill="url(#caroStPaper)" class="caro-st"/>
  </g>
  <rect x="6" y="6" width="432" height="34" rx="13" fill="#0A0A0A"/>
  <rect x="6" y="28" width="432" height="12" fill="#0A0A0A"/>
  <text x="24" y="28" class="hd" fill="#FFE500" font-size="19" font-weight="700" letter-spacing="0.06em">STATS // GITHUB METRICS</text>

  <!-- Stats Rows -->
  <g class="bd" font-size="12.5" font-weight="700" fill="#18181B">
    <text x="26" y="66">Total Stars</text><text x="198" y="66" class="hd" font-size="19" font-weight="800" fill="#0A0A0A" text-anchor="end">{html.escape(stars)}</text>
    <text x="26" y="89">Total Commits</text><text x="198" y="89" class="hd" font-size="19" font-weight="800" fill="#0A0A0A" text-anchor="end">{html.escape(commits)}</text>
    <text x="26" y="112">Pull Requests</text><text x="198" y="112" class="hd" font-size="19" font-weight="800" fill="#0A0A0A" text-anchor="end">{html.escape(prs)}</text>
    <text x="26" y="135">Public Repos</text><text x="198" y="135" class="hd" font-size="19" font-weight="800" fill="#0A0A0A" text-anchor="end">{html.escape(repos)}</text>
    <text x="26" y="158">Contributed To</text><text x="198" y="158" class="hd" font-size="19" font-weight="800" fill="#0A0A0A" text-anchor="end">{html.escape(contribs)}</text>
  </g>

  <!-- Neo-Brutalist Rank Badge -->
  <circle cx="336" cy="108" r="42" fill="#FFE500" stroke="#0A0A0A" stroke-width="3"/>
  <circle cx="336" cy="108" r="34" fill="none" stroke="#0A0A0A" stroke-width="5.5" stroke-linecap="round" class="rank-arc" transform="rotate(-90 336 108)"/>
  <text x="336" y="117" class="hd" fill="#0A0A0A" font-size="34" font-weight="800" text-anchor="middle">{html.escape(rank)}</text>

  <!-- TOP RIGHT: GITHUB STREAK (Pitch Black + Electric Yellow) -->
  <rect x="460" y="12" width="432" height="168" rx="16" fill="#FFE500" stroke="#0A0A0A" stroke-width="3"/>
  <rect x="454" y="6" width="432" height="168" rx="16" fill="#0A0A0A" stroke="#0A0A0A" stroke-width="3"/>
  <text x="474" y="30" class="hd" fill="#FFE500" font-size="19" font-weight="700" letter-spacing="0.06em">STREAK // CONTRIBUTION LOG</text>
  <line x1="454" y1="40" x2="886" y2="40" stroke="#27272A" stroke-width="2"/>

  <!-- 3 Streak Columns -->
  <text x="526" y="96" class="hd" fill="#FFE500" font-size="40" font-weight="800" text-anchor="middle">{html.escape(total_contrib)}</text>
  <text x="526" y="120" class="bd" fill="#FFFDF5" font-size="11.5" font-weight="700" text-anchor="middle">Contributions</text>
  <text x="526" y="140" class="hd" fill="#A1A1AA" font-size="14" text-anchor="middle">2021 – PRESENT</text>

  <line x1="598" y1="56" x2="598" y2="156" stroke="#27272A" stroke-width="2"/>

  <circle cx="670" cy="96" r="34" fill="none" stroke="#FFE500" stroke-width="4"/>
  <g class="flame">
    <polygon points="670,54 662,67 668,67 665,76 677,64 671,64" fill="#FFE500"/>
  </g>
  <text x="670" y="106" class="hd" fill="#FFFDF5" font-size="34" font-weight="800" text-anchor="middle">{html.escape(curr_streak)}</text>
  <text x="670" y="150" class="hd" fill="#FFE500" font-size="16" font-weight="700" text-anchor="middle">CURRENT STREAK</text>

  <line x1="742" y1="56" x2="742" y2="156" stroke="#27272A" stroke-width="2"/>

  <text x="814" y="96" class="hd" fill="#FFE500" font-size="40" font-weight="800" text-anchor="middle">{html.escape(longest_streak)}</text>
  <text x="814" y="120" class="bd" fill="#FFFDF5" font-size="11.5" font-weight="700" text-anchor="middle">Longest Streak</text>
  <text x="814" y="140" class="hd" fill="#A1A1AA" font-size="14" text-anchor="middle">BEST RUN</text>

  <!-- BOTTOM LEFT: TOP LANGUAGES (Yellow Card + Black Bars) -->
  <rect x="12" y="196" width="372" height="158" rx="16" fill="#0A0A0A"/>
  <rect x="6" y="190" width="372" height="158" rx="16" fill="#FFE500" stroke="#0A0A0A" stroke-width="3"/>
  <g clip-path="url(#cs2)">
    <rect x="-16" y="168" width="416" height="200" fill="url(#caroStGold)" class="caro-st"/>
  </g>
  <rect x="6" y="190" width="372" height="34" rx="13" fill="#0A0A0A"/>
  <rect x="6" y="212" width="372" height="12" fill="#0A0A0A"/>
  <text x="24" y="212" class="hd" fill="#FFE500" font-size="19" font-weight="700" letter-spacing="0.06em">TOP // LANGUAGES</text>
{langs_svg}

  <!-- BOTTOM RIGHT: DEV QUOTE CARD (Cream + Yellow Left Accent) -->
  <rect x="400" y="196" width="492" height="158" rx="16" fill="#0A0A0A"/>
  <rect x="394" y="190" width="492" height="158" rx="16" fill="#FFFDF5" stroke="#0A0A0A" stroke-width="3"/>
  <g clip-path="url(#cs3)">
    <rect x="372" y="168" width="536" height="200" fill="url(#caroStPaper)" class="caro-st"/>
  </g>
  <rect x="394" y="190" width="492" height="34" rx="13" fill="#0A0A0A"/>
  <rect x="394" y="212" width="492" height="12" fill="#0A0A0A"/>
  <text x="414" y="212" class="hd" fill="#FFE500" font-size="19" font-weight="700" letter-spacing="0.06em">LOG // ENGINEERING PRINCIPLE</text>

  <rect x="416" y="242" width="6" height="82" rx="3" fill="#FFE500" stroke="#0A0A0A" stroke-width="1.5"/>
  <text x="434" y="266" class="bd" fill="#0A0A0A" font-size="15.5" font-weight="800">{line1}</text>
  <text x="434" y="290" class="bd" fill="#0A0A0A" font-size="15.5" font-weight="800">{line2}</text>
  <rect x="{cur_x}" y="{cur_y}" width="9" height="17" fill="#0A0A0A" class="q-cur"/>
  <text x="862" y="324" class="hd" fill="#0A0A0A" font-size="20" font-weight="800" text-anchor="end">— {html.escape(quote_author.upper())}</text>
  <!-- LIVE_STATS_END -->"""


def replace_block(path: str, new_block: str) -> bool:
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        old = f.read()
    updated = re.sub(
        r"<!-- LIVE_STATS_START -->.*?<!-- LIVE_STATS_END -->",
        new_block,
        old,
        flags=re.S,
    )
    if updated != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(updated)
        return True
    return False


def main():
    gh_hdrs = {}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        gh_hdrs["Authorization"] = f"Bearer {tok}"

    user = json.loads(fetch(f"https://api.github.com/users/{USERNAME}", gh_hdrs))
    repos = str(user.get("public_repos", 33))
    following = str(user.get("following", 1))

    stats_svg = fetch(f"https://github-readme-stats-one.vercel.app/api?username={USERNAME}")
    stats = dict(re.findall(r'data-testid="([^"]+)">\s*([^<]+?)\s*<', stats_svg))
    rank_m = re.search(r'data-testid="rank-circle".*?<text[^>]*>\s*([^<\s]+)\s*</text>', stats_svg, re.S)
    rank = rank_m.group(1) if rank_m else "A+"

    streak_svg = fetch(f"https://github-readme-streak-stats.herokuapp.com/?user={USERNAME}")
    nums = re.findall(r"font-weight='700' font-size='28px'[^>]*>\s*([^<\s]+)\s*</text>", streak_svg)
    total_contrib = nums[0] if len(nums) > 0 else "612"
    curr_streak = nums[1] if len(nums) > 1 else "8"
    longest_streak = nums[2] if len(nums) > 2 else "12"

    langs_svg = fetch(f"https://github-readme-stats-one.vercel.app/api/top-langs/?username={USERNAME}&layout=compact")
    lang_names = re.findall(r'data-testid="lang-name"[^>]*>\s*([^<]+?)\s*<', langs_svg)
    lang_pcts = [float(p.rstrip("%")) for p in re.findall(r'>\s*(\d+\.\d+%)\s*<', langs_svg)]
    langs = list(zip(lang_names, lang_pcts)) or [
        ("JavaScript", 55.8), ("PHP", 29.3), ("Jupyter", 9.4), ("Python", 4.3), ("C++", 1.3)
    ]

    # Pick a crisp quote (<= 88 chars) from live API, otherwise keep iconic quote
    quote_text = "One accurate measurement is worth more than a thousand expert opinions."
    quote_author = "Grace Hopper"
    try:
        q_svg = fetch("https://quotes-github-readme.vercel.app/api?type=horizontal")
        q_m = re.search(r"<h3>(.*?)</h3>\s*<p>\s*-\s*(.*?)\s*</p>", q_svg, re.S)
        if q_m:
            qt = html.unescape(re.sub(r"\s+", " ", q_m.group(1)).strip())
            qa = html.unescape(re.sub(r"\s+", " ", q_m.group(2)).strip())
            if 10 <= len(qt) <= 88:
                quote_text, quote_author = qt, qa
    except Exception:
        pass

    block = render_stats_block(
        stars=stats.get("stars", "2"),
        commits=stats.get("commits", "454"),
        prs=stats.get("prs", "7"),
        repos=repos,
        contribs=stats.get("contribs", "4"),
        rank=rank,
        total_contrib=total_contrib,
        curr_streak=curr_streak,
        longest_streak=longest_streak,
        langs=langs,
        quote_text=quote_text,
        quote_author=quote_author,
    )

    changed_board = replace_block(BOARD_PATH, block)
    replace_block(STATS_PATH, block)

    # Keep FOLLOWING count & Camo cache-buster fresh in README.md when stats change
    with open(README_PATH, encoding="utf-8") as f:
        readme = f.read()
    new_readme = re.sub(
        r"FOLLOWING-\d+-0A0A0A",
        f"FOLLOWING-{following}-0A0A0A",
        readme,
    )
    if changed_board:
        ver_m = re.search(r"arcade-board\.svg\?v=(\d+)", new_readme)
        if ver_m:
            next_v = int(ver_m.group(1)) + 1
            new_readme = new_readme.replace(f"arcade-board.svg?v={ver_m.group(1)}", f"arcade-board.svg?v={next_v}")
    if new_readme != readme:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(new_readme)

    print(f"Synced live stats: commits={stats.get('commits')}, repos={repos}, contrib={total_contrib}, streak={curr_streak}, following={following}")


if __name__ == "__main__":
    main()
