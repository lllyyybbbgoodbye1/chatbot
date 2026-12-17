# 문의봇 프로젝트 지침

오라클 AI Startup Bootcamp 과제. 1인 쇼핑몰 운영자를 위한 고객 문의 분류 웹앱 (Python + Streamlit).
요구사항 원문은 `REQUIREMENTS.md`를 따른다.

## 필수 기능 (Must)
1. 입력한 문의를 배송·환불·결제·기타로 분류한다.
2. 분류에 맞는 안내 답변을 화면에 표시한다.
3. 문의와 답변 기록을 현재 세션의 화면에 계속 남긴다 (`st.session_state`).

Nice 기능(분류별 차트, CSV 다운로드)은 사용자가 정하기 전까지 구현하지 않는다.

## 파일별 역할
- `app.py` — Streamlit 화면과 세션 상태만 담당한다. 처리 로직을 넣지 않는다.
- `backend.py` — 입력 검증, AI(Mock) 호출, 결과 정리. `process_inquiry()`는 예외를 밖으로 던지지 않는다.
- `mock_ai.py` — 키워드 규칙 분류와 Mock 답변. 우선순위: 환불 > 결제 > 배송 > 기타.
- `styles.css` — 색상, 배경 움직임, 패널, 등장 효과 등 화면 스타일 전부. 다크 테마 기본값은 `.streamlit/config.toml`.
- `tests/test_mock_ai.py` — pytest 테스트 (예시 3쌍, 기타, 빈 입력, 키워드 우선순위, 오류 처리).

## 처리 흐름
입력 → `backend.validate_inquiry` → `mock_ai.ask_mock_ai` → 결과 dict → 화면 표시

AI 응답 형식은 `{"category": str, "answer": str}`로 고정한다.
실제 AI로 바꿀 때는 같은 형식을 돌려주는 함수를 만들어 `process_inquiry(text, ai=...)`에 넘긴다.

## Mock 우선 구현 원칙
- 이번 단계는 API 키와 외부 AI 호출 없이 동작해야 한다.
- 답변 문구는 과제용 가상 쇼핑몰 예시이며, 화면에 "과제용 Mock 응답"을 표시한다.
- 키·비밀정보는 `.env` 또는 `.streamlit/secrets.toml`에만 두고 커밋하지 않는다.

## 실행 · 테스트 (my_service 폴더에서)
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m streamlit run app.py
```
