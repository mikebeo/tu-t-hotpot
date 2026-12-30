import streamlit as st
import pandas as pd
from database.connection import query_all
from backend.order_service import get_open_order, create_order, add_item, get_order_items, order_total, send_to_kitchen, close_order
from backend.menu_service import menu_data

def render_pos(user):
    st.title("POS · Gọi món")
    tables = query_all("SELECT * FROM dining_tables ORDER BY id")
    table_map = {t["table_name"]: t for t in tables}
    selected = st.selectbox("Chọn bàn", list(table_map))
    table = table_map[selected]
    existing = get_open_order(table["id"])
    if not existing:
        with st.form("open_table"):
            guests = st.number_input("Số khách", 1, 30, 2)
            start = st.form_submit_button("Mở bàn / Tạo đơn")
            if start:
                create_order(table["id"], user["id"], guests)
                st.rerun()
        st.info("Bàn chưa có đơn đang mở.")
        return
    order_id = existing["id"]
    st.success(f"Đang phục vụ · Đơn #{order_id} · {existing['guest_count']} khách")
    items = menu_data()
    cats = sorted(set(i["category"] for i in items))
    cat = st.selectbox("Danh mục", cats)
    products = [i for i in items if i["category"] == cat]
    with st.form("add_item"):
        product_names = [f"{p['name']} — {p['price']:,.0f}đ" for p in products]
        chosen = st.selectbox("Món ăn", product_names)
        quantity = st.number_input("Số lượng", 1, 50, 1)
        note = st.text_input("Ghi chú", placeholder="Ví dụ: ít cay, không hành...")
        submitted = st.form_submit_button("Thêm vào đơn")
        if submitted:
            p = products[product_names.index(chosen)]
            add_item(order_id, p["id"], int(quantity), note)
            st.success("Đã thêm món.")
            st.rerun()
    st.subheader("Chi tiết đơn hàng")
    order_items = get_order_items(order_id)
    if order_items:
        st.dataframe(pd.DataFrame([{"Món":x["item_name"],"Đơn giá":x["unit_price"],"SL":x["quantity"],
                                    "Ghi chú":x["note"],"Thành tiền":x["unit_price"]*x["quantity"]} for x in order_items]),
                     use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có món trong đơn.")
    st.metric("Tạm tính", f"{order_total(order_id):,.0f} đ")
    c1,c2 = st.columns(2)
    with c1:
        if st.button("Gửi order xuống bếp", use_container_width=True):
            send_to_kitchen(order_id)
            st.success("Đã gửi order.")
    with c2:
        with st.popover("Thanh toán"):
            discount = st.number_input("Giảm giá (đ)", 0, 100000000, 0, step=10000)
            fee = st.number_input("Phí dịch vụ (đ)", 0, 10000000, 0, step=10000)
            vat = st.number_input("VAT (%)", 0.0, 20.0, 0.0, step=0.5)
            method = st.selectbox("Phương thức", ["Tiền mặt","Chuyển khoản","Thẻ"])
            if st.button("Xác nhận thanh toán"):
                total, payment_id = close_order(order_id, int(discount), int(fee), float(vat), method)
                st.success(f"Thanh toán thành công: {total:,.0f}đ · Mã hóa đơn {payment_id}")
                st.rerun()
