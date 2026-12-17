import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import EMPTY_MESSAGE, ERROR_MESSAGE, process_inquiry  # noqa: E402
from mock_ai import ask_mock_ai, classify  # noqa: E402


# 1. 요구사항의 입력·출력 예시 3쌍
@pytest.mark.parametrize(
    "question, expected",
    [
        ("환불하고 싶어요", "[환불] 수령 후 7일 안에 마이페이지에서 신청할 수 있습니다."),
        ("배송 언제 와요?", "[배송] 주문 후 2~3일 안에 도착합니다."),
        ("카드 영수증 주세요", "[결제] 영수증은 마이페이지 > 결제내역에서 받을 수 있습니다."),
    ],
)
def test_requirement_examples(question, expected):
    result = process_inquiry(question)
    assert result["ok"] is True
    assert result["reply"] == expected


@pytest.mark.parametrize(
    "question, category",
    [
        ("반품 신청할게요", "환불"),
        ("주문 취소 가능한가요", "환불"),
        ("택배가 아직 안 왔어요", "배송"),
        ("언제와요", "배송"),
        ("무통장 입금 계좌 알려주세요", "결제"),
    ],
)
def test_similar_questions(question, category):
    assert classify(question) == category


# 2. 기타 문의 처리
def test_other_question():
    result = process_inquiry("사장님 안녕하세요")
    assert result["ok"] is True
    assert result["category"] == "기타"
    assert "구체적으로" in result["answer"]
    assert result["reply"].startswith("[기타]")


# 3. 빈 입력과 공백 입력 처리
@pytest.mark.parametrize("text", ["", "   ", "\n\t ", None])
def test_empty_input(text):
    result = process_inquiry(text)
    assert result["ok"] is False
    assert result["error"] == EMPTY_MESSAGE


def test_input_is_trimmed():
    result = process_inquiry("  환불하고 싶어요  ")
    assert result["question"] == "환불하고 싶어요"
    assert result["category"] == "환불"


def test_too_long_input():
    result = process_inquiry("배송" * 300)
    assert result["ok"] is False


# 4. 여러 분류의 키워드: 우선순위 환불 > 결제 > 배송
@pytest.mark.parametrize(
    "question, category",
    [
        ("배송이 늦어서 환불하고 싶어요", "환불"),
        ("카드 결제 취소해 주세요", "환불"),
        ("결제했는데 배송 언제 와요?", "결제"),
        ("택배 받았는데 영수증도 주세요", "결제"),
    ],
)
def test_keyword_priority(question, category):
    assert ask_mock_ai(question)["category"] == category


# 5. 처리 중 오류가 나도 예외 없이 안내 메시지를 돌려준다
def broken_ai(_text):
    raise RuntimeError("AI 서버 오류")


@pytest.mark.parametrize(
    "ai",
    [
        broken_ai,
        lambda _t: {"answer": "분류 없음"},  # 필수 키 누락
        lambda _t: {"category": "없는분류", "answer": "x"},  # 모르는 분류
        lambda _t: {"category": "배송", "answer": "  "},  # 빈 답변
        lambda _t: None,  # 형식 자체가 잘못됨
    ],
)
def test_ai_error_is_handled(ai):
    result = process_inquiry("환불하고 싶어요", ai=ai)
    assert result["ok"] is False
    assert result["error"] == ERROR_MESSAGE
