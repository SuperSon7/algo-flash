"""Algo-Flash CLI 엔트리포인트"""

import os
import sys

from dotenv import load_dotenv

# 프로젝트 루트를 sys.path에 추가
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

from src.crawler import crawl_all_workbooks
from src.parser import load_problems, parse_all_workbooks, save_problems
from src.sender import pick_problems, send_to_discord


def cmd_crawl():
    """문제 데이터를 크롤링하고 problems.json에 저장한다."""
    print("[crawl] 워크북 크롤링 시작...")
    workbooks = crawl_all_workbooks()
    print(f"\n[crawl] 파싱 시작... ({len(workbooks)}개 파일)")
    categories = parse_all_workbooks(workbooks)
    save_problems(categories)


def cmd_send():
    """오늘의 문제를 Discord로 전송한다."""
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        print("[send] 오류: DISCORD_WEBHOOK_URL 환경변수가 설정되지 않았습니다.")
        print("       .env 파일에 DISCORD_WEBHOOK_URL을 설정하거나 환경변수로 전달하세요.")
        sys.exit(1)

    categories = load_problems()
    if not categories:
        print("[send] 오류: problems.json이 없습니다. 먼저 'crawl' 명령을 실행하세요.")
        sys.exit(1)

    count = int(os.getenv("DAILY_PROBLEM_COUNT", "3"))
    print(f"[send] {count}개 문제 선택 중...")
    problems = pick_problems(categories, count)

    for p in problems:
        print(f"  - [{p['category']}] {p['title']} (BOJ {p['id']})")

    print("\n[send] Discord로 전송 중...")
    send_to_discord(webhook_url, problems)


def cmd_stats():
    """현재 문제 DB 통계를 출력한다."""
    categories = load_problems()
    if not categories:
        print("[stats] problems.json이 없습니다. 먼저 'crawl' 명령을 실행하세요.")
        sys.exit(1)

    total = 0
    print("\n[stats] 카테고리별 문제 수:")
    print("-" * 45)
    for cat in categories:
        count = len(cat["problems"])
        total += count
        print(f"  {cat['category']:<30} {count:>3}문제")
    print("-" * 45)
    print(f"  {'합계':<30} {total:>3}문제\n")

    # 히스토리 정보
    from src.sender import load_history
    history = load_history()
    sent = len(history.get("sent_ids", []))
    print(f"  전송 완료: {sent}/{total}문제 ({sent/total*100:.1f}%)" if total else "")


def main():
    usage = """
Algo-Flash - 알고리즘 사고 훈련기

사용법:
  python -m src.main <command>

명령어:
  crawl   문제 데이터 크롤링 (GitHub → problems.json)
  send    오늘의 문제를 Discord로 전송
  stats   현재 DB 통계 확인
"""
    if len(sys.argv) < 2:
        print(usage)
        sys.exit(1)

    command = sys.argv[1]
    commands = {
        "crawl": cmd_crawl,
        "send": cmd_send,
        "stats": cmd_stats,
    }

    if command not in commands:
        print(f"알 수 없는 명령: {command}")
        print(usage)
        sys.exit(1)

    commands[command]()


if __name__ == "__main__":
    main()
