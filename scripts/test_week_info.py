"""get_week_info() 회귀 테스트 — 발행 주차 판정이 요일에 따라 어긋나지 않는지 확인.

2026-12-14 사고 재발 방지용이다. 일요일 예약이 월요일 새벽(UTC)에 뒤늦게 실행됐을 때
'다음 월요일'을 목표로 잡아 다음 호를 한 주 일찍 발행해 버렸고, 그 탓에 토요일 아침
정규 발행이 멱등 건너뛰기로 사라졌다.

  금·토·일 실행 → 다가오는 월요일이 속한 주 (= 아직 공개 안 된 다음 호)
  월~목  실행 → 이번 주 (= 지금 사이트에 걸려 있어야 하는 호)

`python scripts/test_week_info.py` 로 실행. 실패하면 비정상 종료한다.
curate.yml이 큐레이션 전에 이 테스트를 돌린다.
"""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from curate import get_week_info  # noqa: E402

# (실행 시각 UTC, 기대 주차 ID, 설명)
CASES = [
    # 2026-W51 발행 주기 — 목표는 12/14~12/19 주
    ("2026-12-11 15:09", "2026-W51", "금 1차 예약(토 00:09 KST)"),
    ("2026-12-11 18:37", "2026-W51", "금 백업 예약"),
    ("2026-12-12 07:35", "2026-W51", "토 — 13시간 지연 도착"),
    ("2026-12-12 16:23", "2026-W51", "토 안전망"),
    ("2026-12-13 17:11", "2026-W51", "일 최종 안전망"),
    ("2026-12-14 05:18", "2026-W51", "월 — 일요일 예약이 11시간 지연(사고 지점)"),
    ("2026-12-14 07:00", "2026-W51", "월 오전 지각 실행"),
    ("2026-12-15 12:00", "2026-W51", "화 지각 실행"),
    ("2026-12-17 23:59", "2026-W51", "목 밤 — 아직 이번 호"),
    # 경계: 금요일 00:00 UTC부터 다음 호로 넘어간다
    ("2026-12-18 00:00", "2026-W52", "금 00:00 UTC — 다음 호 시작"),
    ("2026-12-18 15:09", "2026-W52", "금 1차 예약 — 다음 호"),
    ("2026-12-20 17:11", "2026-W52", "일 최종 안전망 — 같은 호"),
    # 연말 ISO 주차 경계
    ("2026-12-25 15:09", "2026-W53", "금 — 12/28~1/2 호"),
    ("2027-01-01 15:09", "2027-W01", "금 — 해 넘어가는 호"),
]


def main() -> int:
    fails = []
    for stamp, expected, note in CASES:
        now = datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        got, label = get_week_info(now)
        mark = "OK  " if got == expected else "FAIL"
        if got != expected:
            fails.append(f"{stamp} UTC → {got} (기대 {expected}) — {note}")
        print(f"{mark} {stamp} UTC ({'월화수목금토일'[now.weekday()]}) → {got}  {label}  | {note}")

    if fails:
        print("\n발행 주차 판정 실패:")
        for f in fails:
            print("  - " + f)
        return 1
    print(f"\n{len(CASES)}건 모두 통과.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
