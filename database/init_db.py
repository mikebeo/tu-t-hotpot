from pathlib import Path
from database.connection import get_connection

def init_db():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema)
        if conn.execute("SELECT COUNT(*) FROM dining_tables").fetchone()[0] == 0:
            conn.executemany("INSERT INTO dining_tables(table_name,capacity) VALUES (?,?)",
                             [(f"Bàn {i:02d}", 4 if i <= 12 else 6) for i in range(1,21)])
        if conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
            conn.executemany("INSERT INTO categories(name) VALUES (?)",
                             [("Nước lẩu",),("Thịt",),("Hải sản",),("Rau & Nấm",),("Mì & Đậu",),("Đồ uống",)])
        if conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0] == 0:
            cats = {r["name"]: r["id"] for r in conn.execute("SELECT * FROM categories")}
            demo = [
                (cats["Nước lẩu"],"Lẩu Tứ Xuyên","Nước lẩu cay tê kiểu Sichuan",299000),
                (cats["Nước lẩu"],"Lẩu nấm thanh ngọt","Nước dùng nấm và rau củ",259000),
                (cats["Thịt"],"Bò Mỹ cuộn","Ba chỉ bò Mỹ thái lát",189000),
                (cats["Thịt"],"Ba chỉ heo","Ba chỉ heo tươi",129000),
                (cats["Hải sản"],"Tôm sú","Tôm sú tươi",159000),
                (cats["Hải sản"],"Mực lá","Mực lá cắt khoanh",149000),
                (cats["Rau & Nấm"],"Set nấm tổng hợp","Nấm kim châm, đùi gà, bào ngư",89000),
                (cats["Rau & Nấm"],"Rau theo mùa","Đĩa rau tổng hợp",59000),
                (cats["Mì & Đậu"],"Mì udon","Mì udon Nhật Bản",39000),
                (cats["Đồ uống"],"Trà tắc","Trà tắc nhà làm",29000),
            ]
            conn.executemany("INSERT INTO menu_items(category_id,name,description,price) VALUES (?,?,?,?)", demo)
