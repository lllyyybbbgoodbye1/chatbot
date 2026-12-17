"""입력 검증 → AI(Mock) 호출 → 결과 정리.

화면(app.py)은 process_inquiry()의 결과만 보고 표시한다.
결과 형식:
    성공: {"ok": True, "question", "category", "answer", "reply"}
    실패: {"ok": False, "question", "error"}
"""

from mock_ai import CATEGORIES, ask_mock_ai

MAX_LENGTH = 500

EMPTY_MESSAGE = "문의 내용을 입력해 주세요."
TOO_LONG_MESSAGE = f"문의는 {MAX_LENGTH}자 이내로 입력해 주세요."
ERROR_MESSAGE = "문의를 처리하는 중 문제가 생겼습니다. 잠시 후 다시 시도해 주세요."


def validate_inquiry(text) -> str | None:
    """문제가 있으면 안내 문구를, 없으면 None을 돌려준다."""
    if not isinstance(text, str) or not text.strip():
        return EMPTY_MESSAGE
    if len(text.strip()) > MAX_LENGTH:
        return TOO_LONG_MESSAGE
    return None


def format_reply(category: str, answer: str) -> str:
    return f"[{category}] {answer}"


def process_inquiry(text, ai=ask_mock_ai) -> dict:
    """문의 하나를 처리한다. 어떤 경우에도 예외를 밖으로 던지지 않는다.

    ai: 문의 문자열을 받아 {"category", "answer"}를 돌려주는 함수.
        나중에 실제 AI 호출 함수로 바꿔 끼울 수 있다.
    """
    problem = validate_inquiry(text)
    if problem:
        return {"ok": False, "question": text, "error": problem}

    question = text.strip()
    try:
        result = ai(question)
        category = result["category"]
        answer = str(result["answer"]).strip()
        if category not in CATEGORIES or not answer:
            raise ValueError(f"잘못된 응답 형식: {result!r}")
    except Exception:
        return {"ok": False, "question": question, "error": ERROR_MESSAGE}

    return {
        "ok": True,
        "question": question,
        "category": category,
        "answer": answer,
        "reply": format_reply(category, answer),
    }
