
import streamlit as st
from google import genai
from backend.menu_service import menu_data


def render_chatbot():

    # CSS cho cửa sổ chatbot nổi
    st.markdown("""
    <style>
    .st-key-hotpot_chat_widget {
        position: fixed !important;
        bottom: 20px !important;
        left: 20px !important;
        width: 360px !important;
        max-width: calc(100vw - 40px) !important;
        z-index: 999999 !important;
        background: #fffaf1 !important;
        border: 1px solid #d8c5a5 !important;
        border-radius: 16px !important;
        padding: 12px !important;
        box-shadow: 0 5px 25px rgba(0,0,0,0.25) !important;
    }
    .st-key-hotpot_chat_widget button {
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

    if "hotpot_chat_open" not in st.session_state:
        st.session_state.hotpot_chat_open = False

    if "customer_chat_history" not in st.session_state:
        st.session_state.customer_chat_history = []

    with st.container(key="hotpot_chat_widget"):

        if not st.session_state.hotpot_chat_open:

            if st.button(
                "🤖 HOTPOT AI · Tư vấn món ăn",
                use_container_width=True,
                key="open_hotpot_chat"
            ):
                st.session_state.hotpot_chat_open = True
                st.rerun()

        else:

            c1, c2 = st.columns([4, 1])

            with c1:
                st.markdown("### 🍲 HOTPOT AI")

            with c2:
                if st.button("✕", key="close_hotpot_chat"):
                    st.session_state.hotpot_chat_open = False
                    st.rerun()

            st.caption("Trợ lý tư vấn món ăn của HOTPOT MENU")

            for msg in st.session_state.customer_chat_history:
                if msg["role"] == "user":
                    st.markdown(f"**Bạn:** {msg['content']}")
                else:
                    st.markdown(f"**🤖 HOTPOT AI:** {msg['content']}")

            prompt = st.text_input(
                "Tin nhắn",
                placeholder="Bạn muốn ăn món gì?",
                key="customer_chat_input"
            )

            if st.button(
                "Gửi tin nhắn",
                use_container_width=True,
                key="send_customer_chat"
            ):

                if prompt.strip():

                    st.session_state.customer_chat_history.append({
                        "role": "user",
                        "content": prompt
                    })

                    try:
                        api_key = st.secrets["GEMINI_API_KEY"]
                        client = genai.Client(api_key=api_key)

                        items = menu_data()

                        menu_context = "\n".join(
                            f"- {m['name']}: {m['price']:,} VND, "
                            f"danh mục {m['category']}"
                            for m in items
                        )

                        history = "\n".join(
                            f"{'Khách' if m['role'] == 'user' else 'Trợ lý'}: "
                            f"{m['content']}"
                            for m in st.session_state.customer_chat_history
                        )

                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=(
                                "Bạn là HOTPOT AI, trợ lý tư vấn của nhà hàng "
                                "HOTPOT MENU. Trả lời bằng tiếng Việt, thân thiện. "
                                "Tư vấn món ăn và giá dựa trên menu bên dưới. "
                                "Không được tự bịa món hoặc giá. "
                                "Nếu không có thông tin, hãy nói rõ.\n\n"
                                f"MENU DATABASE:\n{menu_context}\n\n"
                                f"LỊCH SỬ HỘI THOẠI:\n{history}"
                            )
                        )

                        answer = response.text or "Xin lỗi, tôi chưa có câu trả lời."

                    except Exception as e:
                        answer = (
                            f"Xin lỗi, hiện tại AI chưa thể phản hồi "
                            f"({type(e).__name__})."
                        )

                    st.session_state.customer_chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                    st.rerun()
