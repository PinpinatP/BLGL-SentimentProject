import os
import re
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_POPULAR

# โหลดค่าตัวแปรจากไฟล์ .env
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "blgl_sentiment")

# สร้าง Connection เชื่อมต่อ MySQL
engine = create_engine(
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

# รายชื่อคลิป Pilot ทั้ง 6 เรื่อง
VIDEO_LIST = [
    {"category": "BL", "title": "Still Holding Up Like The Moon", "url": "https://youtu.be/Pi5m4qxFlh4?si=737wReqRF5iqJbMW"},
    {"category": "BL", "title": "The Scent of Sorrow", "url": "https://youtu.be/ejY3WS_Byek?si=Enb-q6yWNj8GteIL"},
    {"category": "BL", "title": "The HALO", "url": "https://youtu.be/BxoDDMjgyE0?si=3lhCZmFQisT1ein_"},
    {"category": "GL", "title": "Love's Echoes", "url": "https://youtu.be/zPQOTSkbBHs?si=OCR-4hg1hQahWnz-"},
    {"category": "GL", "title": "Juliet & Juliet", "url": "https://youtu.be/AXmCUd_uPOY?si=jYuFUVdrD6Xm-ESn"},
    {"category": "GL", "title": "Starlight Girl", "url": "https://youtu.be/fm6Vdcvu8Yw?si=Sn5hLKpEj9U8JTIi"},
]


def init_database():
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS series_pilots (
                series_id INT AUTO_INCREMENT PRIMARY KEY,
                category VARCHAR(10) NOT NULL,
                series_title VARCHAR(255) NOT NULL,
                youtube_url VARCHAR(255) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS pilot_comments (
                comment_id INT AUTO_INCREMENT PRIMARY KEY,
                series_id INT NOT NULL,
                comment_text TEXT NOT NULL,
                likes INT DEFAULT 0,
                sentiment VARCHAR(20) DEFAULT NULL,
                extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (series_id) REFERENCES series_pilots(series_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """))


def has_thai(text_input):
    return bool(re.search(r'[\u0E00-\u0E7F]', str(text_input)))


def parse_likes(raw_votes):
    """แปลงยอดไลก์จาก YouTube เช่น '730', '1,234', '1.2K', '1.5 พัน' ให้เป็นจำนวนเต็ม"""
    if raw_votes is None:
        return 0
    s = str(raw_votes).strip().replace(",", "")
    if not s:
        return 0

    multipliers = [
        ("ล้าน", 1_000_000),
        ("แสน", 100_000),
        ("หมื่น", 10_000),
        ("พัน", 1_000),
        ("b", 1_000_000_000),
        ("m", 1_000_000),
        ("k", 1_000),
    ]
    s_lower = s.lower()
    for suffix, mult in multipliers:
        if suffix in s_lower:
            num_part = re.search(r'\d+(?:\.\d+)?', s_lower)
            return int(float(num_part.group()) * mult) if num_part else 0

    num_part = re.search(r'\d+', s)
    return int(num_part.group()) if num_part else 0


def get_or_create_series(conn, category, title, url):
    """คืนค่า series_id เดิมหากมีอยู่ในฐานข้อมูลแล้ว เพื่อป้องกันข้อมูลซ้ำเมื่อรันสคริปต์ใหม่"""
    existing = conn.execute(
        text("SELECT series_id FROM series_pilots WHERE youtube_url = :url LIMIT 1"),
        {"url": url},
    ).fetchone()
    if existing:
        return existing[0]

    result = conn.execute(
        text("INSERT INTO series_pilots (category, series_title, youtube_url) VALUES (:cat, :title, :url)"),
        {"cat": category, "title": title, "url": url},
    )
    return result.lastrowid


def run_etl(max_comments_per_video=400):
    init_database()
    downloader = YoutubeCommentDownloader()
    all_comments_for_csv = []

    for video in VIDEO_LIST:
        category = video["category"].strip()
        title = video["title"].strip()
        url = video["url"].strip()
        print(f"กำลังดึงข้อมูล: [{category}] {title} ...")

        with engine.begin() as conn:
            series_id = get_or_create_series(conn, category, title, url)
            existing_rows = conn.execute(
                text("SELECT comment_text FROM pilot_comments WHERE series_id = :sid"),
                {"sid": series_id},
            ).fetchall()
            existing_comments = {row[0] for row in existing_rows}

        try:
            comments = downloader.get_comments_from_url(url, sort_by=SORT_BY_POPULAR)
            batch_comments = []
            seen_in_run = set()
            count = 0

            for comment in comments:
                clean_text = comment.get("text", "").strip()
                likes = parse_likes(comment.get("votes", 0))

                if has_thai(clean_text) and len(clean_text) > 5 and clean_text not in seen_in_run:
                    seen_in_run.add(clean_text)

                    if clean_text not in existing_comments:
                        batch_comments.append({
                            "series_id": series_id,
                            "comment_text": clean_text,
                            "likes": likes,
                            "sentiment": None,
                        })

                    all_comments_for_csv.append({
                        "series_id": series_id,
                        "category": category,
                        "series_title": title,
                        "comment_text": clean_text,
                        "likes": likes,
                        "sentiment": "",
                    })
                    count += 1

                if count >= max_comments_per_video:
                    break

            if batch_comments:
                df_batch = pd.DataFrame(batch_comments)
                df_batch.to_sql("pilot_comments", con=engine, if_exists="append", index=False)

            print(f" -> ดึงข้อมูลได้ {count} คอมเมนต์ (บันทึกใหม่ลง MySQL จำนวน {len(batch_comments)} รายการ)")

        except Exception as e:
            print(f" -> เกิดข้อผิดพลาดกับคลิป {title}: {e}")

    os.makedirs("data", exist_ok=True)
    output_path = os.path.join("data", "comments_for_labeling.csv")
    df_all = pd.DataFrame(all_comments_for_csv)
    df_all.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"\nเสร็จสมบูรณ์! เก็บข้อมูลทั้งหมด {len(df_all)} รายการ และสร้างไฟล์ '{output_path}' เรียบร้อย")


if __name__ == "__main__":
    run_etl()
