
import streamlit as st
from database.connection import query_all, get_connection
from backend.menu_service import menu_data
from backend.order_service import add_item
from chatbot.assistant import render_chatbot


def render_customer():
    render_chatbot()

    st.markdown("""
    <style>
    /* Main background */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #FFF8ED !important;
        color: #30251F !important;
    }

    /* Main text */
    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4,
    .stApp p,
    .stApp span,
    .stApp label,
    .stApp li,
    [data-testid="stMarkdownContainer"] {
        color: #30251F !important;
    }

    /* Branding */
    .stApp h1 {
    color: #FFFFFF !important;
}

/* White branding text */
.stApp [data-testid="stMarkdownContainer"] h1 {
    color: #FFFFFF !important;
}

/* White restaurant subtitle */
.stApp [data-testid="stMarkdownContainer"] p {
    color: #FFFFFF !important;
}

/* White Admin login */
[data-testid="stSidebar"] *,
[data-testid="stExpander"] * {
    color: #FFFFFF !important;
}

    /* Bold text */
    .stApp strong,
    .stApp b {
        color: #30251F !important;
        font-weight: 700 !important;
    }

    /* Sidebar and Admin login */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] *,
    [data-testid="stExpander"],
    [data-testid="stExpander"] * {
        color: #30251F !important;
    }

    /* Input fields */
    .stApp input,
    .stApp textarea,
    .stApp select,
    .stApp [data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #30251F !important;
        border-color: #C8BBA8 !important;
    }

    /* Buttons */
    .stApp button {
        background-color: #176B50 !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
        border: 1px solid #176B50 !important;
    }

    .stApp button * {
        color: #FFFFFF !important;
    }

    /* Chatbot */
    .st-key-hotpot_chat_widget {
        background-color: #FFF8ED !important;
        color: #30251F !important;
    }

    </style>
    """, unsafe_allow_html=True)

    # Restaurant branding
    st.markdown("""
    <div style="
        text-align:center;
        padding:20px 0;
        color:#30251F;
    ">
        <h1 style="
            color:#762C28 !important;
            font-size:42px;
            font-weight:800;
        ">
            火锅 · HOTPOT MENU
        </h1>
        <p style="
            color:#30251F !important;
            font-size:18px;
            font-weight:700;
        ">
            ASIAN HOTPOT RESTAURANT
        </p>
        <p style="
            color:#66564B !important;
            font-size:14px;
        ">
            Fresh ingredients · Authentic Asian flavors
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 🍲 Khám phá thực đơn")

    items = menu_data()

    if not items:
        st.warning("Hiện chưa có món ăn.")
        return

    categories = ["Tất cả"] + sorted(
        set(i["category"] for i in items)
    )

    category = st.selectbox(
        "Danh mục món ăn",
        categories
    )

    products = items if category == "Tất cả" else [
        i for i in items if i["category"] == category
    ]

    if "customer_cart" not in st.session_state:
        st.session_state.customer_cart = {}

    # Menu products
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

    st.divider()
    st.header("🛒 Giỏ hàng")

    cart = st.session_state.customer_cart

    if not cart:
        st.info("Bạn chưa chọn món nào.")
        return

    # Cart items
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
                if st.button(
                    "Xóa",
                    key=f"remove_{pid}"
                ):
                    del cart[pid]
                    st.rerun()

    if not cart:
        st.info("Giỏ hàng đang trống.")
        return

    subtotal = sum(
        item["price"] * item["quantity"]
        for item in cart.values()
    )

    st.metric(
        "Tổng tiền",
        f"{subtotal:,.0f} VND"
    )

    st.divider()
    st.header("📋 Thông tin đặt món")

    tables = query_all(
        """
        SELECT *
        FROM dining_tables
        WHERE status='Available'
        ORDER BY id
        """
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
        1,
        30,
        2
    )

    customer_name = st.text_input(
        "Tên khách hàng"
    )

    customer_phone = st.text_input(
        "Số điện thoại"
    )

    if st.button(
        "🍲 XÁC NHẬN ĐẶT MÓN",
        use_container_width=True
    ):
        if (
            not customer_name.strip()
            or not customer_phone.strip()
        ):
            st.error(
                "Vui lòng nhập tên và số điện thoại."
            )
            return

        table = table_map[selected_table]

        try:
            with get_connection() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO orders
                    (table_id, staff_id, guest_count, status)
                    VALUES (?, NULL, ?, 'Sent')
                    """,
                    (table["id"], int(guests))
                )

                order_id = cur.lastrowid

                for pid, item in cart.items():
                    menu_item = conn.execute(
                        """
                        SELECT name, price
                        FROM menu_items
                        WHERE id=? AND available=1
                        """,
                        (pid,)
                    ).fetchone()

                    if not menu_item:
                        raise ValueError(
                            f"Món {item['name']} hiện không còn bán."
                        )

                    conn.execute(
                        """
                        INSERT INTO order_items
                        (
                            order_id,
                            menu_item_id,
                            item_name,
                            unit_price,
                            quantity,
                            note,
                            status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, 'New')
                        """,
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
                    """
                    UPDATE dining_tables
                    SET status='Occupied'
                    WHERE id=?
                    """,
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
            st.error(
                f"Không thể đặt món: {e}"
            )

    if st.session_state.get("customer_order_id"):
        st.success(
            f"Đơn hàng gần nhất của bạn: "
            f"#{st.session_state.customer_order_id}"
        )
