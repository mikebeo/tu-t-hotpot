
import streamlit as st
from database.connection import query_all, get_connection
from backend.menu_service import menu_data
from chatbot.assistant import render_chatbot


def render_customer():
    # Giao diện riêng cho trang khách hàng
    st.markdown("""
    <style>
    /* Nền và chữ chính */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #FFF8ED !important;
        color: #30251F !important;
    }

    /* Tiêu đề và nội dung */
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4,
    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] li,
    [data-testid="stMain"] span,
    [data-testid="stMain"] .stMarkdown {
        color: #30251F;
    }

    /* Chữ phụ */
    [data-testid="stMain"] [data-testid="stCaptionContainer"] {
        color: #66564B !important;
    }

    /* Ô nhập liệu */
    [data-testid="stMain"] input,
    [data-testid="stMain"] textarea {
        background-color: #FFFFFF !important;
        color: #30251F !important;
        border: 1px solid #C8BBA8 !important;
    }

    /* Nút bấm */
    [data-testid="stMain"] .stButton button,
    [data-testid="stMain"] button[kind="primary"],
    [data-testid="stMain"] button[kind="secondary"] {
        background-color: #176B50 !important;
        color: #FFFFFF !important;
        border: 1px solid #176B50 !important;
        border-radius: 9px !important;
        font-weight: 700 !important;
    }

    [data-testid="stMain"] button p,
    [data-testid="stMain"] button span {
        color: #FFFFFF !important;
    }

    /* Khung món ăn và giỏ hàng */
    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFCF6 !important;
        border-color: #E5D8C5 !important;
        border-radius: 12px !important;
    }

    /* Đường phân cách */
    [data-testid="stMain"] hr {
        border-color: #DCCDB9 !important;
    }

    /* Tiêu đề thương hiệu */
    .customer-brand h1 {
        color: #FFFFFF !important;
    }

    .customer-brand p {
        color: #F2E6D5 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # Chatbot
    render_chatbot()

    # Tiêu đề nhà hàng
    st.markdown("""
    <div class="customer-brand"
         style="background:#263D32;
                padding:24px 15px;
                border-radius:14px;
                text-align:center;
                margin-bottom:25px;">
        <h1 style="font-size:38px;margin-bottom:5px;">
            火锅 · HOTPOT MENU
        </h1>
        <p style="margin:0;font-weight:600;">
            ASIAN HOTPOT RESTAURANT
        </p>
        <p style="margin-top:6px;font-size:14px;">
            Fresh ingredients · Authentic Asian flavors
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 🍲 Khám phá thực đơn")

    items = menu_data()

    if not items:
        st.warning("Hiện chưa có món ăn.")
        return

    categories = ["Tất cả"] + sorted(set(i["category"] for i in items))

    category = st.selectbox(
        "Danh mục món ăn",
        categories
    )

    products = items if category == "Tất cả" else [
        i for i in items if i["category"] == category
    ]

    if "customer_cart" not in st.session_state:
        st.session_state.customer_cart = {}

    # Danh sách món ăn
    for product in products:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])

            with c1:
                st.subheader(product["name"])
                st.caption(product.get("description", ""))
                st.write(f"**{product['price']:,} VND**")

            with c2:
                if st.button(
                    "＋ Thêm",
                    key=f"add_{product['id']}"
                ):
                    cart = st.session_state.customer_cart
                    pid = product["id"]

                    cart[pid] = cart.get(pid, {
                        "name": product["name"],
                        "price": product["price"],
                        "quantity": 0,
                        "note": ""
                    })

                    cart[pid]["quantity"] += 1
                    st.rerun()

    # Giỏ hàng
    st.divider()
    st.header("🛒 Giỏ hàng")

    cart = st.session_state.customer_cart

    if not cart:
        st.info("Bạn chưa chọn món nào.")
        return

    for pid, item in list(cart.items()):
        with st.container(border=True):
            st.write(f"**{item['name']}**")

            c1, c2, c3 = st.columns([2, 2, 1])

            with c1:
                item["quantity"] = st.number_input(
                    "Số lượng",
                    min_value=1,
                    max_value=50,
                    value=item["quantity"],
                    key=f"qty_{pid}"
                )

            with c2:
                item["note"] = st.text_input(
                    "Ghi chú",
                    value=item["note"],
                    key=f"note_{pid}"
                )

            with c3:
                if st.button("Xóa", key=f"remove_{pid}"):
                    del cart[pid]
                    st.rerun()

    if not cart:
        st.info("Giỏ hàng đang trống.")
        return

    subtotal = sum(
        item["price"] * item["quantity"]
        for item in cart.values()
    )

    st.metric("Tổng tiền", f"{subtotal:,.0f} VND")

    # Thông tin đặt món
    st.divider()
    st.header("📋 Thông tin đặt món")

    tables = query_all(
        """SELECT * FROM dining_tables
        WHERE status='Available'
        ORDER BY id"""
    )

    if not tables:
        st.warning("Hiện không còn bàn trống.")
        return

    table_map = {
        t["table_name"]: t for t in tables
    }

    selected_table = st.selectbox(
        "Chọn bàn",
        list(table_map)
    )

    guests = st.number_input(
        "Số khách",
        min_value=1,
        max_value=30,
        value=2
    )

    customer_name = st.text_input("Tên khách hàng")
    customer_phone = st.text_input("Số điện thoại")

    if st.button(
        "🍲 XÁC NHẬN ĐẶT MÓN",
        use_container_width=True
    ):
        if not customer_name.strip() or not customer_phone.strip():
            st.error("Vui lòng nhập tên và số điện thoại.")
            return

        table = table_map[selected_table]

        try:
            with get_connection() as conn:
                cur = conn.execute(
                    """INSERT INTO orders
                    (table_id, staff_id, guest_count, status)
                    VALUES (?, NULL, ?, 'Sent')""",
                    (table["id"], int(guests))
                )

                order_id = cur.lastrowid

                for pid, item in cart.items():
                    menu_item = conn.execute(
                        """SELECT name, price FROM menu_items
                        WHERE id=? AND available=1""",
                        (pid,)
                    ).fetchone()

                    if not menu_item:
                        raise ValueError(
                            f"Món {item['name']} hiện không còn bán."
                        )

                    conn.execute(
                        """INSERT INTO order_items
                        (order_id, menu_item_id, item_name,
                         unit_price, quantity, note, status)
                        VALUES (?, ?, ?, ?, ?, ?, 'New')""",
                        (
                            order_id,
                            pid,
                            menu_item["name"],
                            menu_item["price"],
                            item["quantity"],
                            item["note"]
                        )
                    )

                conn.execute(
                    """UPDATE dining_tables
                    SET status='Occupied'
                    WHERE id=?""",
                    (table["id"],)
                )

                conn.commit()

            st.session_state.customer_cart = {}
            st.session_state.customer_order_id = order_id

            st.success(
                f"Đặt món thành công! Mã đơn hàng: #{order_id}"
            )

            st.balloons()

        except Exception as e:
            st.error(f"Không thể đặt món: {e}")

    if st.session_state.get("customer_order_id"):
        st.success(
            f"Đơn hàng gần nhất của bạn: "
            f"#{st.session_state.customer_order_id}"
        )
