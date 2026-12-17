"""문의 분류와 Mock 답변 생성.

실제 AI로 교체할 때는 ask_mock_ai()와 같은 형식
{"category": str, "answer": str} 을 돌려주는 함수를 만들면 된다.
"""

# 분류 우선순위: 위에 있을수록 먼저 적용한다.
# 여러 분류의 키워드가 함께 나오면 환불 > 결제 > 배송 순서로 정한다.
# (돈이 돌아가야 하는 환불 문의를 가장 먼저 챙기기 위해서)
CATEGORY_KEYWORDS = [
    ("환불", ["환불", "반품", "취소", "교환", "돌려받"]),
    ("결제", ["결제", "카드", "영수증", "입금", "무통장", "할부", "계산서", "결재"]),
    ("배송", ["배송", "택배", "도착", "언제와", "언제오", "출고", "송장", "배달"]),
]

OTHER = "기타"

# 과제용 가상 쇼핑몰의 예시 답변
ANSWERS = {
    "환불": "수령 후 7일 안에 마이페이지에서 신청할 수 있습니다.",
    "결제": "영수증은 마이페이지 > 결제내역에서 받을 수 있습니다.",
    "배송": "주문 후 2~3일 안에 도착합니다.",
    OTHER: "문의 내용을 조금 더 구체적으로 알려 주세요. (예: 배송, 환불, 결제 관련)",
}

CATEGORIES = [name for name, _ in CATEGORY_KEYWORDS] + [OTHER]


def classify(text: str) -> str:
    """키워드 규칙으로 문의를 분류한다. 띄어쓰기는 무시한다."""
    compact = "".join(text.split())
    for category, keywords in CATEGORY_KEYWORDS:
        if any(keyword in compact for keyword in keywords):
            return category
    return OTHER


def ask_mock_ai(text: str) -> dict:
    """Mock AI 호출. 분류와 안내 답변을 돌려준다."""
    category = classify(text)
    return {"category": category, "answer": ANSWERS[category]}
