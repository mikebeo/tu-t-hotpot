import streamlit as st
import pandas as pd
from database.connection import query_all

def render_dashboard():
    st.title("火锅  Tổng quan nhà hàng")
    st.caption("Tổng quan hoạt động kinh doanh")
    payments = query_all("SELECT * FROM payments WHERE date(paid_at)=date('now','localtime')")
    revenue = sum(x["total"] for x in payments)
    orders = len(payments)
    occupied = query_all("SELECT COUNT(*) AS n FROM dining_tables WHERE status='Occupied'")[0]["n"]
    avg = revenue // orders if orders else 0
    a,b,c,d = st.columns(4)
    a.metric("Doanh thu hôm nay", f"{revenue:,.0f} đ")
    b.metric("Hóa đơn", orders)
    c.metric("Bàn đang phục vụ", occupied)
    d.metric("Giá trị TB", f"{avg:,.0f} đ")
    st.subheader("Doanh thu 7 ngày gần nhất")
    rows = query_all("""SELECT date(paid_at) AS day, SUM(total) AS revenue
                        FROM payments WHERE paid_at >= datetime('now','-6 days')
                        GROUP BY date(paid_at) ORDER BY day""")
    if rows:
        st.bar_chart(pd.DataFrame([dict(r) for r in rows]).set_index("day"))
    else:
        st.info("Chưa có dữ liệu thanh toán. Hãy tạo đơn thử nghiệm ở màn hình POS.")
    st.subheader("Đơn hàng gần đây")
    recent = query_all("""SELECT p.id,p.total,p.method,p.paid_at,t.table_name
                          FROM payments p JOIN orders o ON p.order_id=o.id
                          JOIN dining_tables t ON o.table_id=t.id
                          ORDER BY p.id DESC LIMIT 8""")
    if recent:
        st.dataframe(pd.DataFrame([dict(r) for r in recent]), use_container_width=True, hide_index=True)
