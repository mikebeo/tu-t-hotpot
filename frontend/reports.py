import streamlit as st
import pandas as pd
from database.connection import query_all
from security.permissions import require_role

def render_reports(user):
    st.title("Báo cáo kinh doanh")
    try:
        require_role(user, ["Admin","Manager"])
    except PermissionError as e:
        st.error(str(e)); return
    rows = query_all("""SELECT date(paid_at) AS day, COUNT(*) AS bills, SUM(total) AS revenue
                        FROM payments GROUP BY date(paid_at) ORDER BY day DESC LIMIT 30""")
    if rows:
        df = pd.DataFrame([dict(r) for r in rows])
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.bar_chart(df.set_index("day")["revenue"])
        st.download_button("Tải báo cáo CSV", df.to_csv(index=False).encode("utf-8-sig"),
                           "hotpot_revenue.csv", "text/csv")
    else:
        st.info("Chưa có dữ liệu báo cáo.")
