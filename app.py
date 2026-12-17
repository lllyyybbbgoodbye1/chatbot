"""문의봇 - Streamlit 화면과 세션 상태 관리. 스타일은 styles.css에 있다."""

from pathlib import Path

import streamlit as st

from backend import process_inquiry

EXAMPLES = [
    ("🚚 배송 문의", "배송 언제 와요?"),
    ("↩️ 환불 문의", "환불하고 싶어요"),
    ("💳 결제 문의", "카드 영수증 주세요"),
]

st.set_page_config(page_title="문의봇", page_icon="💬", initial_sidebar_state=260)
st.html(Path(__file__).with_name("styles.css"))

state = st.session_state
state.setdefault("history", [])  # [{"question", "category", "answer", "reply"}]
state.setdefault("notice", None)  # 저장하지 않는 안내/오류 문구
state.setdefault("fresh", None)  # 방금 추가된 대화 번호 (등장 효과를 한 번만 주기 위함)
state.setdefault("hero_shown", False)


def submit(text):
    """입력창과 예시 버튼이 함께 쓰는 처리 흐름. 콜백이라 제출 1번에 1번 실행된다."""
    result = process_inquiry(text)
    if result["ok"]:
        state.history.append(
            {k: result[k] for k in ("question", "category", "answer", "reply")}
        )
        state.fresh = len(state.history) - 1
        state.notice = None
    else:
        state.notice = result["error"]


def submit_chat():
    submit(state.chat_text)


def message_input():
    if state.notice:
        st.warning(state.notice)
    st.chat_input("고객 문의를 입력하세요", key="chat_text", on_submit=submit_chat)


# ---- 사이드바 ----
with st.sidebar:
    with st.container(key="side_intro"):
        st.header("💬 문의봇")
        st.write("고객 문의를 분류하고 안내 답변을 보여줍니다.")
    with st.container(key="side_card"):
        st.badge("Mock 모드", color="green")
        st.metric("이번 세션 문의 수", len(state.history))
    with st.container(key="mock_note"):
        st.markdown("⚠️ **과제용 Mock 응답**  \n실제 쇼핑몰 정책이 아닙니다.")

# 이번 실행에서만 등장 효과를 줄 대상. 다음 재실행에서는 적용되지 않는다.
fresh, state.fresh = state.fresh, None

# ---- 첫 화면 ----
if not state.history:
    hero_key = "hero" if state.hero_shown else "hero_enter"
    state.hero_shown = True
    with st.container(key=hero_key):
        st.markdown("# 어떤 고객 문의를 도와드릴까요?", text_alignment="center")
        st.markdown("문의를 입력하거나 예시를 눌러 보세요.", text_alignment="center")
        with st.container(key="chat_panel_empty"):
            message_input()
        with st.container(key="examples"):
            for col, (label, question) in zip(st.columns(3), EXAMPLES):
                col.button(
                    label, help=question, on_click=submit, args=(question,), width="stretch"
                )

# ---- 대화 화면 ----
else:
    latest = state.history[-1]
    with st.container(key="chat_head", horizontal=True, vertical_alignment="center"):
        st.markdown("### 💬 문의봇", width="stretch")
        with st.container(key="latest", horizontal=True, vertical_alignment="center", width="content"):
            st.markdown("최근 분류 결과", width="content")
            st.badge(latest["category"], color="violet")

    with st.container(key="chat_panel"):
        with st.container(height=350, border=False, key="chat_log", autoscroll=True):
            for i, item in enumerate(state.history):
                enter = "_enter" if i == fresh else ""
                with st.container(key=f"q{enter}_{i}"):
                    with st.chat_message("user"):
                        st.text(item["question"])  # 사용자 입력은 순수 텍스트로만 표시
                with st.container(key=f"a{enter}_{i}"):
                    with st.chat_message("assistant"):
                        st.badge(item["category"], color="blue")
                        st.text(item["answer"])
        message_input()
