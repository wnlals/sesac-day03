"""AI타임스 기사 목록을 최대 10쪽까지 CSV로 저장합니다.

실행: python collect/aitimes.py

목록 페이지만 요청하며 개별 기사 본문이나 요약은 수집하지 않습니다.
"""

from __future__ import annotations

import csv
import json
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen


BASE_URL = "https://www.aitimes.com/news/articleList.html"
OUTPUT_PATH = Path(__file__).resolve().parent / "news_aitimes.csv"
PROGRESS_PATH = Path(__file__).resolve().parent / ".aitimes-progress.json"
MAX_PAGES = 10
REQUEST_DELAY_SECONDS = 1
USER_AGENT = "Mozilla/5.0 (compatible; AITimesArticleListCollector/1.0)"

ARTICLE_PATH = "/news/articleView.html"
DATE_RE = re.compile(
    r"(?<!\d)(?:(?P<year>20\d{2})[-./])?(?P<month>\d{1,2})[-./]"
    r"(?P<day>\d{1,2})\s+(?P<hour>\d{1,2}):(?P<minute>\d{2})(?!\d)"
)
AUTHOR_RE = re.compile(r"(?:[가-힣]{2,6}(?:\s+[가-힣]{1,6})?\s*기자|AI타임스)\s*$")
CSV_FIELDS = ["title", "date", "author", "url"]


@dataclass
class Element:
    tag: str
    attrs: dict[str, str]
    parent: Element | None = None
    children: list[Element] = field(default_factory=list)
    parts: list[str | Element] = field(default_factory=list)

    def text(self) -> str:
        return clean_text(" ".join(part if isinstance(part, str) else part.text() for part in self.parts))


class ArticleListParser(HTMLParser):
    """표준 라이브러리 HTML 파서로 목록 항목과 텍스트를 읽습니다."""

    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Element("document", {})
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Element(tag, {key: value or "" for key, value in attrs}, self.stack[-1])
        self.stack[-1].children.append(node)
        self.stack[-1].parts.append(node)
        if tag not in self.VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        # 잘못 닫힌 태그가 있어도 다음 항목 파싱을 계속합니다.
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        self.stack[-1].parts.append(data)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def walk(node: Element):
    yield node
    for child in node.children:
        yield from walk(child)


def article_index_url(page: int) -> str:
    return f"{BASE_URL}?{urlencode({'page': page, 'view_type': 'sm'})}"


def fetch_html(url: str) -> str:
    request = Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"},
    )
    with urlopen(request, timeout=20) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def find_article_links(root: Element, page_url: str) -> list[tuple[Element, str]]:
    result = []
    seen = set()
    for node in walk(root):
        href = node.attrs.get("href", "").strip()
        if node.tag != "a" or ARTICLE_PATH not in href or not node.text():
            continue
        absolute_url = urljoin(page_url, href)
        if absolute_url not in seen:
            seen.add(absolute_url)
            result.append((node, absolute_url))
    return result


def find_entry(anchor: Element) -> Element:
    """가장 가까운 기사 항목을 찾고, 없으면 제목 주변으로 제한합니다."""
    node = anchor.parent
    fallback = node or anchor
    while node is not None:
        classes = node.attrs.get("class", "").lower().split()
        if any(name in classes for name in ("list-item", "article-item", "list-block", "article-list")):
            return node
        node = node.parent
    return fallback


def normalize_date(value: str) -> str:
    match = DATE_RE.search(value)
    if not match:
        return ""

    now = datetime.now()
    year = int(match.group("year") or now.year)
    month = int(match.group("month"))
    # 목록의 월-일에는 연도가 없으므로 현재 시점과 가까운 연도를 보정합니다.
    if not match.group("year"):
        if now.month == 1 and month == 12:
            year -= 1
        elif now.month == 12 and month == 1:
            year += 1
    try:
        published = datetime(
            year,
            month,
            int(match.group("day")),
            int(match.group("hour")),
            int(match.group("minute")),
        )
    except ValueError:
        return ""
    return published.strftime("%Y-%m-%d %H:%M")


def article_row(anchor: Element, url: str) -> dict[str, str]:
    title = anchor.text()
    entry = find_entry(anchor)
    entry_text = entry.text()

    # 날짜와 기자는 기사 목록의 메타데이터에서만 읽습니다. 본문/요약은
    # CSV 필드에 넣지 않고, 기사 상세 페이지도 요청하지 않습니다.
    date_match = DATE_RE.search(entry_text)
    date = normalize_date(date_match.group(0)) if date_match else ""
    before_date = entry_text[: date_match.start()] if date_match else entry_text

    author = ""
    for item in walk(entry):
        classes = item.attrs.get("class", "").lower()
        if any(label in classes for label in ("byline", "writer", "author")):
            author = item.text()
            if author:
                break
    if not author:
        author_match = AUTHOR_RE.search(before_date)
        if author_match:
            author = clean_text(author_match.group(0))

    return {"title": title, "date": date, "author": author, "url": url}


def collect_page(page: int) -> list[dict[str, str]]:
    page_url = article_index_url(page)
    parser = ArticleListParser()
    parser.feed(fetch_html(page_url))
    return [article_row(anchor, url) for anchor, url in find_article_links(parser.root, page_url)]


def load_existing_rows() -> dict[str, dict[str, str]]:
    rows: dict[str, dict[str, str]] = {}
    if not OUTPUT_PATH.exists():
        return rows
    with OUTPUT_PATH.open("r", newline="", encoding="utf-8-sig") as csv_file:
        for old_row in csv.DictReader(csv_file):
            url = (old_row.get("url") or "").strip()
            if url:
                # 이전 버전 CSV가 있으면 링크/제목을 보존하고 새 목록 메타데이터로 보완합니다.
                rows[url] = {
                    "title": old_row.get("title", ""),
                    "date": old_row.get("date") or old_row.get("published_at", ""),
                    "author": old_row.get("author", ""),
                    "url": url,
                }
    return rows


def load_completed_page() -> int:
    try:
        data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
        return max(0, min(MAX_PAGES, int(data.get("completed_page", 0))))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0


def atomic_write(path: Path, writer) -> None:
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    writer(temporary_path)
    temporary_path.replace(path)


def save_csv(rows: dict[str, dict[str, str]]) -> None:
    def write(path: Path) -> None:
        with path.open("w", newline="", encoding="utf-8-sig") as csv_file:
            csv_writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
            csv_writer.writeheader()
            csv_writer.writerows(rows.values())

    atomic_write(OUTPUT_PATH, write)


def save_progress(page: int) -> None:
    def write(path: Path) -> None:
        path.write_text(json.dumps({"completed_page": page}), encoding="utf-8")

    atomic_write(PROGRESS_PATH, write)


def collect() -> dict[str, dict[str, str]]:
    rows = load_existing_rows()
    completed_page = load_completed_page()
    if completed_page:
        print(f"이미 수집한 {completed_page}쪽은 건너뜁니다.")

    requested = False
    for page in range(completed_page + 1, MAX_PAGES + 1):
        if requested:
            time.sleep(REQUEST_DELAY_SECONDS)
        try:
            page_rows = collect_page(page)
        except (HTTPError, URLError, TimeoutError) as error:
            print(f"{page}쪽 요청 실패: {error}. 다음 실행에서 이어서 수집합니다.")
            break
        requested = True

        if not page_rows:
            print(f"{page}쪽에서 기사를 찾지 못해 수집을 멈춥니다.")
            break

        for row in page_rows:
            rows[row["url"]] = row
        # 페이지 단위로 저장해 중간 종료 시에도 완료된 쪽을 보존합니다.
        save_csv(rows)
        save_progress(page)
        print(f"{page}/{MAX_PAGES}쪽 완료: {len(page_rows)}건, 누적 {len(rows)}건")

    return rows


def main() -> None:
    rows = collect()
    print(f"완료: {len(rows)}건을 {OUTPUT_PATH}에 저장했습니다.")


if __name__ == "__main__":
    main()
