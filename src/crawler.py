"""GitHub 크롤러 - encrypted-def/basic-algo-lecture 저장소에서 워크북 파일을 가져온다."""

import requests

REPO = "encrypted-def/basic-algo-lecture"
BRANCH = "master"
WORKBOOK_DIR = "workbook"
API_BASE = f"https://api.github.com/repos/{REPO}/contents/{WORKBOOK_DIR}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{WORKBOOK_DIR}"


def get_workbook_file_list():
    """GitHub API로 workbook 디렉토리의 .md 파일 목록을 가져온다."""
    resp = requests.get(API_BASE, timeout=15)
    resp.raise_for_status()
    files = []
    for item in resp.json():
        name = item["name"]
        if name.endswith(".md"):
            files.append(name)
    return sorted(files)


def fetch_workbook_content(filename):
    """Raw URL로 워크북 마크다운 파일의 내용을 가져온다."""
    url = f"{RAW_BASE}/{filename}"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    return resp.text


def crawl_all_workbooks():
    """모든 워크북 파일을 크롤링하여 {filename: content} 딕셔너리로 반환한다."""
    file_list = get_workbook_file_list()
    workbooks = {}
    for filename in file_list:
        print(f"  크롤링 중: {filename}")
        content = fetch_workbook_content(filename)
        workbooks[filename] = content
    return workbooks
