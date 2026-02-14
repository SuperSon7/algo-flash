"""마크다운 파서 - 워크북 .md 파일에서 BOJ 문제 정보를 추출한다."""

import json
import os
import re

PROBLEMS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "problems.json")

# .md 파일 최상단의 H1 헤딩에서 알고리즘명 추출 (예: # BFS, # Union-Find)
H1_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)

# 마크다운 테이블 행에서 문제 정보를 추출하는 정규표현식
# 형식: | 문제 분류 | 문제번호 | [제목](링크) | 정답 코드 |
TABLE_ROW_RE = re.compile(
    r"\|\s*(.+?)\s*\|\s*(\d+)\s*\|\s*\[(.+?)\]\(https://www\.acmicpc\.net/problem/(\d+)\)\s*\|"
)


def extract_category_from_content(content, filename):
    """마크다운 콘텐츠의 H1 헤딩에서 알고리즘명을 추출한다.

    예: '# BFS' → 'BFS'
        '# Union-Find' → 'Union-Find'
        '# 다이나믹 프로그래밍' → '다이나믹 프로그래밍'
    """
    match = H1_RE.search(content)
    if match:
        return match.group(1).strip()
    # H1이 없는 경우 파일명에서 추출 (fallback)
    return filename.replace(".md", "")


def parse_workbook(filename, content):
    """워크북 마크다운 내용을 파싱하여 문제 리스트를 반환한다."""
    category = extract_category_from_content(content, filename)
    problems = []
    seen_ids = set()

    for match in TABLE_ROW_RE.finditer(content):
        difficulty = match.group(1).strip()
        problem_id = int(match.group(2))
        title = match.group(3).strip()
        link_id = int(match.group(4))

        # 중복 방지
        if problem_id in seen_ids:
            continue
        seen_ids.add(problem_id)

        # 구분선 또는 헤더 행 스킵
        if difficulty in (":--:", "문제 분류"):
            continue

        problems.append({
            "id": problem_id,
            "title": title,
            "link": f"https://www.acmicpc.net/problem/{link_id}",
            "difficulty": difficulty.replace("✔", "").strip(),
        })

    return {"category": category, "problems": problems}


def parse_all_workbooks(workbooks):
    """모든 워크북을 파싱하여 카테고리별 문제 리스트를 반환한다."""
    all_categories = []

    for filename, content in workbooks.items():
        result = parse_workbook(filename, content)
        if result["problems"]:
            all_categories.append(result)
            print(f"  파싱 완료: {result['category']} ({len(result['problems'])}문제)")

    return all_categories


def save_problems(categories):
    """파싱된 문제 데이터를 problems.json에 저장한다."""
    os.makedirs(os.path.dirname(PROBLEMS_FILE), exist_ok=True)
    with open(PROBLEMS_FILE, "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False, indent=2)
    total = sum(len(c["problems"]) for c in categories)
    print(f"\n  저장 완료: {PROBLEMS_FILE}")
    print(f"  총 {len(categories)}개 카테고리, {total}개 문제")


def load_problems():
    """problems.json에서 문제 데이터를 로드한다."""
    if not os.path.exists(PROBLEMS_FILE):
        return None
    with open(PROBLEMS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
