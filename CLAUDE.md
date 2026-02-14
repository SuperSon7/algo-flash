# Algo-Flash

알고리즘 사고 훈련 시스템. 바킹독 강좌에서 문제를 크롤링하고 Discord로 매일 전송한다.

## Tech Stack
- Python 3.x
- requests, python-dotenv
- Discord Webhook
- GitHub Actions (자동화)

## Project Structure
```
src/crawler.py   # GitHub Raw URL로 workbook .md 크롤링
src/parser.py    # H1 헤딩 기반 카테고리 추출, 테이블 파싱
src/sender.py    # Discord Embed 전송, 히스토리 관리
src/main.py      # CLI: crawl / send / stats
data/            # problems.json (커밋됨), history.json (gitignored)
```

## Commands
```bash
python3 -m src.main crawl   # 크롤링
python3 -m src.main send    # Discord 전송
python3 -m src.main stats   # 통계
```

## Code Style
- 한글 docstring, 한글 print 메시지
- snake_case 함수/변수
- 타입 힌트 선호
- 환경변수는 .env + python-dotenv로 관리

## Important
- .env 파일은 절대 커밋하지 않는다 (Webhook URL 포함)
- problems.json의 category 필드는 .md 파일의 H1 헤딩에서 추출한 값이다
- Discord 스포일러는 길이 통일 패딩을 적용한다 (유추 방지)
