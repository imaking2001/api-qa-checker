"""API 상태를 점검하고 스크립트와 같은 폴더에 qa_report.csv를 저장합니다."""

import csv
from pathlib import Path
from time import perf_counter_ns

import requests


URLS = [
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://httpbin.org/status/404",
    "https://httpbin.org/status/500",
    "https://httpbin.org/delay/3",
    "https://this-domain-does-not-exist-12345.com",
]
TIMEOUT_SECONDS = 2
MAX_RESPONSE_MS = 2000
REPORT_PATH = Path(__file__).resolve().with_name("qa_report.csv")
HEADERS = ("URL", "상태코드", "응답시간(ms)", "판정", "실패사유")


def check_url(url):
    start = perf_counter_ns()
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        status = response.status_code
    except requests.exceptions.Timeout:
        status = "TIMEOUT"
        reason = f"TIMEOUT ({TIMEOUT_SECONDS * 1000}ms 초과)"
    except requests.exceptions.ConnectionError:
        status = "ERROR"
        reason = "CONNECTION ERROR"
    except requests.exceptions.RequestException:
        status = "ERROR"
        reason = "REQUEST ERROR"
    else:
        reason = "" if status == 200 else f"HTTP {status}"

    elapsed_ms = (perf_counter_ns() - start) / 1_000_000
    # 경계값에서 판정이 바뀌지 않도록 표시할 때만 반올림합니다.
    if status == 200 and elapsed_ms > MAX_RESPONSE_MS:
        reason = f"SLOW RESPONSE ({MAX_RESPONSE_MS}ms 초과)"
    result = "FAIL" if reason else "PASS"
    return url, status, f"{elapsed_ms:.2f}", result, reason


def print_table(rows):
    width = max([len(HEADERS[0])] + [len(row[0]) for row in rows])
    print(f"{'URL':<{width}} | 상태코드 | 응답시간(ms) | 판정")
    print("-+-".join(["-" * width, "-" * 8, "-" * 12, "-" * 4]))
    for url, status, elapsed_ms, result, _ in rows:
        print(f"{url:<{width}} | {status!s:^8} | {elapsed_ms:>12} | {result}")


def print_summary(rows):
    failures = [(url, reason) for url, _, _, result, reason in rows if result == "FAIL"]
    total = len(rows)
    failed = len(failures)
    print("\n[QA 실행 요약]")
    print(f"총 점검: {total}건 | PASS: {total - failed}건 | FAIL: {failed}건")

    print("\n[FAIL 상세 목록]")
    if not failures:
        print("실패한 URL이 없습니다.")
        return
    width = max(len(url) for url, _ in failures)
    for url, reason in failures:
        print(f"{url:<{width}} | {reason}")


def main():
    rows = [check_url(url) for url in URLS]
    print_table(rows)
    print_summary(rows)
    with REPORT_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        writer.writerows(rows)
    print(f"\n저장 완료: {REPORT_PATH}")


if __name__ == "__main__":
    main()
