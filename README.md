# API QA Checker (`api_checker.py`)

반복적인 수동 API 점검을 자동화하고, 정상·에러·지연·연결 실패 케이스를 일괄 판정해 CSV 리포트로 저장하는 경량 Python QA 스크립트입니다.

## 주요 기능
- **다중 URL 일괄 점검:** `requests` 기반으로 여러 API 엔드포인트의 HTTP 상태코드 및 응답시간(ms) 측정
- **자동 PASS / FAIL 판정:** `HTTP 200` 및 `2000ms 이하` 조건 충족 시 `PASS`, 그 외 `FAIL` 분류
- **예외 방어 설계:** `Timeout`, `ConnectionError`, `RequestException` 발생 시 중단 없이 `TIMEOUT` / `ERROR`로 기록
- **요약 및 리포트 출력:** 터미널에 `[QA 실행 요약]`과 `[FAIL 상세 목록]` 출력 + `qa_report.csv` 자동 저장

## 실행 결과 예시
- 총 점검: 5건 | PASS: 1건 | FAIL: 4건
- `404`, `500`, `TIMEOUT (2000ms 초과)`, `CONNECTION ERROR` 케이스별 실패 사유 자동 분류 확인
