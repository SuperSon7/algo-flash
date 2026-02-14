"""Discord Webhook 전송 - 매일 랜덤 문제를 Discord 채널로 보낸다."""

import json
import os
import random
from datetime import datetime

import requests

HISTORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "history.json")


def load_history():
    """전송 이력을 로드한다."""
    if not os.path.exists(HISTORY_FILE):
        return {"sent_ids": [], "last_reset": None}
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(history):
    """전송 이력을 저장한다."""
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def pick_problems(categories, count=3):
    """서로 다른 카테고리에서 count개의 문제를 무작위로 선택한다.

    이미 보낸 문제는 제외하고, 모든 문제를 다 보냈으면 히스토리를 리셋한다.
    """
    history = load_history()
    sent_ids = set(history["sent_ids"])

    # 보낼 수 있는 문제가 있는 카테고리만 필터링
    available = []
    for cat in categories:
        unsent = [p for p in cat["problems"] if p["id"] not in sent_ids]
        if unsent:
            available.append({"category": cat["category"], "problems": unsent})

    # 모든 문제를 다 보냈으면 리셋
    if not available:
        print("  모든 문제를 전송 완료! 히스토리를 리셋합니다.")
        history = {"sent_ids": [], "last_reset": datetime.now().isoformat()}
        save_history(history)
        sent_ids = set()
        available = [{"category": c["category"], "problems": c["problems"]} for c in categories]

    # 서로 다른 카테고리에서 선택
    random.shuffle(available)
    selected = []
    for cat in available:
        if len(selected) >= count:
            break
        problem = random.choice(cat["problems"])
        selected.append({"category": cat["category"], **problem})

    # 히스토리 업데이트
    for p in selected:
        history["sent_ids"].append(p["id"])
    save_history(history)

    return selected


def build_embed(problems):
    """Discord Embed 메시지를 구성한다."""
    today = datetime.now().strftime("%Y-%m-%d")

    # 스포일러 길이 통일을 위해 가장 긴 카테고리명 기준으로 패딩
    max_len = max(len(p["category"]) for p in problems)
    pad_len = max(max_len, 12)  # 최소 12자

    fields = []
    for i, p in enumerate(problems, 1):
        cat_name = p["category"]
        # 고정 너비 공백(U+2007 FIGURE SPACE)으로 패딩하여 스포일러 블록 크기 통일
        padded = cat_name + "\u2007" * (pad_len - len(cat_name))

        fields.append({
            "name": f"문제 {i}: {p['title']} (BOJ {p['id']})",
            "value": (
                f"[문제 링크]({p['link']})\n"
                f"난이도 분류: {p['difficulty']}\n"
                f"알고리즘: ||{padded}||"
            ),
            "inline": False,
        })

    return {
        "embeds": [
            {
                "title": f"오늘의 알고리즘 사고 훈련 ({today})",
                "description": (
                    "아래 문제들의 **제약 조건(N)**을 확인하고,\n"
                    "**5~10분간** 시간복잡도와 사용할 알고리즘을 분석해보세요.\n\n"
                    "분석이 끝나면 스포일러를 클릭하여 정답 카테고리를 확인하세요!"
                ),
                "color": 0x5865F2,  # Discord blurple
                "fields": fields,
                "footer": {"text": "Algo-Flash | 알고리즘 사고 훈련기"},
            }
        ]
    }


def send_to_discord(webhook_url, problems):
    """Discord Webhook으로 문제를 전송한다."""
    payload = build_embed(problems)
    resp = requests.post(webhook_url, json=payload, timeout=10)
    resp.raise_for_status()
    print(f"  Discord 전송 완료! ({len(problems)}문제)")
    return True
