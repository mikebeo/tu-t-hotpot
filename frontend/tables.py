import streamlit as st
from database.connection import query_all

def render_tables(user):
    st.title("Quản lý bàn")
    rows = query_all("""SELECT t.*,o.id AS order_id,o.guest_count
                        FROM dining_tables t LEFT JOIN orders o ON o.table_id=t.id
                        AND o.status NOT IN ('Paid','Cancelled')""")
    cols = st.columns(4)
    for i,t in enumerate(rows):
        with cols[i%4]:
            color = {"Available":"🟢","Occupied":"🔴","Reserved":"🟡"}.get(t["status"],"⚪")
            with st.container(border=True):
                st.subheader(f"{color} {t['table_name']}")
                st.caption(f"Sức chứa: {t['capacity']} khách")
                st.write(t["status"])
                if t["order_id"]:
                    st.caption(f"Đơn #{t['order_id']} · {t['guest_count']} khách")
    st.caption("🟢 Trống · 🔴 Đang phục vụ · 🟡 Đặt trước")
