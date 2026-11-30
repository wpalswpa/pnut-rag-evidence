# 이 저장소의 공개 범위와 확인 기준

2026-11-30에 피넛 최신판 기준으로 다시 정했다. 그 전 판(웹 시연판 설명, 모델 수립 계획)은 Git 이력에 남아 있다.

## 이루려는 것

로그인 없이 이 저장소만 보고 세 가지를 확인할 수 있게 한다.

1. AI가 약관을 어떤 순서로, 얼마만큼 읽는가(MCP 조회 도구).
2. AI에게 넘기는 원문이 약관 원본과 맞는가(표 읽기).
3. AI가 쓴 답의 근거가 약관에 실제로 있는가(답의 근거 대조).

독자는 피넛을 처음 보는 개발자와 면접관이다. 서비스 코드와 약관 DB는 비공개로 두고, 설계 문서와 실제 실행 기록, 측정 결과 파일을 공개한다.

## 담는 것과 빼는 것

| 담는 것 | 파일 | 근거가 되는 원본 |
|---|---|---|
| MCP 도구 설계 | `docs/mcp.md` | 서비스 설계서 22.41·22.50 |
| 실제 호출 기록 | `evidence/mcp-demo.json`, 만든 스크립트 `evidence/run_mcp_demo.py` | 작성자 컴퓨터의 약관 DB에 실제 MCP 클라이언트로 접속해 기록 |
| 표 읽기 측정 | `docs/parsing-pipeline.md` | 서비스 설계서 22.32, 파싱 평가 보고서 |
| 답의 근거 대조 측정 | `docs/answer-check.md`, `evidence/answer-check.json` | 인용 평가 요약 파일(같은 정답 세트, 해시 기록) |
| 검색 범위 실험(다시 돌릴 수 있음) | `retrieval.py`, `examples/`, `evidence/retrieval-record.json`, `docs/provenance.md` | 2026-10-12 로컬 실행 기록 |
| 웹 화면과 호출 기록 그림 | `docs/images/`, `docs/screenshots.md`, `evidence/screenshots.json`, `evidence/make_mcp_figure.py` | 작성자 컴퓨터에서 띄운 최신판(2026-11-30), 호출 기록 |

빼는 것: 서비스 코드 전체, 약관 PDF와 DB, 접속 주소·계정·키, 사용자 질문 기록, 사업 계획, 서비스의 옛 이름.

## 확인 기준

| 요구 | 확인 방법 | 통과 기준 |
|---|---|---|
| README의 숫자가 기록 파일과 같다 | `tests/test_evidence.py` | 호출 기록·답 대조 기록에서 다시 센 값이 README 값과 같음 |
| 호출 기록이 실제 실행에서 나왔다 | 기록의 시각, 서버 코드 해시, 만든 스크립트 | 기록 7단계가 스크립트 순서와 같고, 도구 7개 목록과 오류 안내 문장이 들어 있음 |
| 답 대조 값이 원본 요약과 같다 | `evidence/answer-check.json`의 원본 해시 | 네 판의 정답 세트 해시가 모두 같음 |
| 검색 범위 실험이 다시 돈다 | `python -m unittest discover -s tests`, `python retrieval.py`, `python evidence/check_record.py` | GitHub Actions에서 Ubuntu·Windows 모두 통과 |
| 공개하면 안 되는 것이 없다 | 검사와 사람 확인 | 접속 주소·비밀번호·옛 이름 0건 |

## 하지 않는 것

- 이 저장소만으로 약관 DB나 MCP 서버를 다시 띄우지 않는다. 호출 기록은 다시 계산이 아니라 내용 확인만 한다.
- 도구를 쓴 AI의 최종 답이 나아졌다고 주장하지 않는다. 아직 재지 않았다.
- 보험금 지급 여부를 판정하지 않는다.
