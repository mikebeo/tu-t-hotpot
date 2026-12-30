import streamlit as st
import pandas as pd
from backend.menu_service import categories, menu_data, add_menu_item
from security.permissions import require_role

def render_menu(user):
    st.title("Quản lý thực đơn")
    try:
        require_role(user, ["Admin","Manager"])
    except PermissionError as e:
        st.error(str(e)); return
    cats = categories()
    with st.expander("Thêm món mới"):
        with st.form("new_menu_item"):
            cat = st.selectbox("Danh mục", cats, format_func=lambda x:x["name"])
            name = st.text_input("Tên món")
            desc = st.text_input("Mô tả")
            price = st.number_input("Giá bán (đ)", 0, 100000000, 50000, step=1000)
            if st.form_submit_button("Thêm món"):
                if name.strip():
                    add_menu_item(cat["id"], name.strip(), desc.strip(), int(price))
                    st.success("Đã thêm món.")
                    st.rerun()
                else:
                    st.error("Vui lòng nhập tên món.")
    rows = menu_data()
    st.dataframe(pd.DataFrame([{"Danh mục":r["category"],"Tên món":r["name"],
                                "Mô tả":r["description"],"Giá":r["price"]} for r in rows]),
                 use_container_width=True, hide_index=True)
