import streamlit as st
import pandas as pd
from database.connection import query_all
from backend.order_service import update_item_status

def render_kitchen(user):
    st.title("厨房 · Màn hình bếp")
    rows = query_all("""SELECT i.*,o.id AS order_no,t.table_name
                        FROM order_items i JOIN orders o ON i.order_id=o.id
                        JOIN dining_tables t ON o.table_id=t.id
                        WHERE o.status NOT IN ('Paid','Cancelled') AND i.status!='Served'
                        ORDER BY i.id""")
    if not rows:
        st.success("Không có món đang chờ chế biến.")
        return
    for item in rows:
        with st.container(border=True):
            a,b,c = st.columns([3,2,2])
            a.markdown(f"**{item['item_name']} × {item['quantity']}**")
            a.caption(f"{item['table_name']} · Đơn #{item['order_no']}")
            if item["note"]:
                a.warning(item["note"])
            b.write(f"Trạng thái: {item['status']}")
            next_status = {"New":"Preparing","Preparing":"Ready","Ready":"Served"}.get(item["status"])
            if next_status and c.button(f"Chuyển: {next_status}", key=f"item_{item['id']}"):
                update_item_status(item["id"], next_status)
                st.rerun()
