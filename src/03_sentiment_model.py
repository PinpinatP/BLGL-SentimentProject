import argparse
import os
import re
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from dotenv import load_dotenv
from pythainlp.corpus import thai_stopwords
from pythainlp.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sqlalchemy import create_engine, text

# 1. โหลดค่าการเชื่อมต่อ MySQL จาก .env
load_dotenv()
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "blgl_sentiment")

VALID_LABELS = ["Negative", "Neutral", "Positive"]

# คงคำปฏิเสธและคำบอกระดับความรู้สึกไว้ ไม่ตัดออกเป็น Stopwords
SENTIMENT_KEEP_WORDS = {
    "ไม่", "ไม่ได้", "ไม่มี", "ไม่ใช่", "อย่า",
    "น้อย", "มาก", "ดี", "แย่", "สุด", "เกิน", "ค่อย", "ยัง",
}
STOP_WORDS = set(thai_stopwords()) - SENTIMENT_KEEP_WORDS


def get_engine():
    return create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    )


# 2. ฟังก์ชันทำความสะอาดและตัดคำภาษาไทย (Thai NLP Preprocessing)
def preprocess_thai(text_input):
    # เก็บเฉพาะตัวอักษรไทยและช่องว่าง (ตัดอีโมจิ ตัวเลข อักขระพิเศษออก)
    clean = re.sub(r"[^\u0E00-\u0E7F\s]", "", str(text_input))
    # ตัดคำด้วย engine มาตรฐาน newmm
    tokens = word_tokenize(clean, engine="newmm", keep_whitespace=False)
    # กรองคำฟุ่มเฟือย (Stopwords) ออก โดยยังคงคำสำคัญเชิงความรู้สึกไว้
    filtered = [w for w in tokens if w not in STOP_WORDS and len(w) > 1]
    return " ".join(filtered)


def save_confusion_matrix(y_true, y_pred, accuracy, output_path="images/confusion_matrix.png"):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cm = confusion_matrix(y_true, y_pred, labels=VALID_LABELS)

    plt.figure(figsize=(6, 5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=VALID_LABELS,
        yticklabels=VALID_LABELS,
    )
    plt.title(f"Sentiment Model Confusion Matrix (Accuracy: {accuracy:.2%})")
    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()
    print(f" -> บันทึกภาพ Confusion Matrix ที่ '{output_path}' เรียบร้อย")


def run_sentiment_pipeline(eval_only=False, update_db=True):
    input_path = os.path.join("data", "comments_for_labeling.csv")
    print(f"1. กำลังโหลดข้อมูลจาก {input_path} ...")
    df = pd.read_csv(input_path)

    # ทำความสะอาดข้อมูลคอลัมน์ข้อความเบื้องต้น
    df["series_title"] = df["series_title"].astype(str).str.strip()
    df["sentiment"] = df["sentiment"].fillna("").astype(str).str.strip()

    # แยกข้อมูลส่วนที่ติดป้ายกำกับแล้ว (ใช้สอนโมเดล)
    labeled_df = df[df["sentiment"].isin(VALID_LABELS)].copy()
    print(f" -> พบข้อมูลที่ติดป้ายกำกับแล้วจำนวน {len(labeled_df)} แถว จากทั้งหมด {len(df)} แถว")
    print(labeled_df["sentiment"].value_counts(), "\n")

    if len(labeled_df) < 15:
        print("ข้อควรระวัง: ข้อมูลที่ติดป้ายกำกับมีน้อยเกินไป แนะนำให้เพิ่มอย่างน้อย 50-100 แถวครับ")
        return

    print("2. กำลังตัดคำภาษาไทย (PyThaiNLP) ...")
    labeled_df["cleaned_text"] = labeled_df["comment_text"].apply(preprocess_thai)

    # แบ่งข้อมูล Train 80% / Test 20% โดยรักษาสัดส่วนคลาส (stratify)
    class_counts = labeled_df["sentiment"].value_counts()
    stratify_col = labeled_df["sentiment"] if (class_counts >= 2).all() else None
    X_train, X_test, y_train, y_test = train_test_split(
        labeled_df["cleaned_text"],
        labeled_df["sentiment"],
        test_size=0.2,
        random_state=42,
        stratify=stratify_col,
    )

    # แปลงข้อความเป็นเวกเตอร์ตัวเลขด้วย TF-IDF และเทรนโมเดล Logistic Regression
    print("3. กำลังเทรนโมเดล Machine Learning ...")
    vectorizer = TfidfVectorizer(max_features=2000, ngram_range=(1, 2))
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    model.fit(X_train_vec, y_train)

    # ประเมินผลความแม่นยำและสร้างภาพ Confusion Matrix
    y_pred = model.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n--- ผลการทดสอบโมเดล (Accuracy: {acc:.2%}) ---")
    print(classification_report(y_test, y_pred, labels=VALID_LABELS, zero_division=0))
    save_confusion_matrix(y_test, y_pred, acc)

    if eval_only:
        print("\n[eval-only] ข้ามการเขียนทับไฟล์ CSV และฐานข้อมูล MySQL")
        return

    # 4. นำโมเดลไปทำนายคอมเมนต์ทั้งหมดในไฟล์ (รวมแถวที่ยังไม่ได้ติดป้าย)
    print("4. กำลังทำนายผลคอมเมนต์ทั้งหมดในชุดข้อมูล ...")
    df["cleaned_text"] = df["comment_text"].apply(preprocess_thai)
    all_vec = vectorizer.transform(df["cleaned_text"])
    df["predicted_sentiment"] = model.predict(all_vec)

    # หากแถวไหนติดป้ายเองไว้แล้ว ให้ยึดป้ายที่ติดเองเป็นหลัก ส่วนแถวว่างให้ใช้ค่าที่โมเดลทำนาย
    df["final_sentiment"] = df.apply(
        lambda row: row["sentiment"] if row["sentiment"] in VALID_LABELS else row["predicted_sentiment"],
        axis=1,
    )

    # บันทึกผลลัพธ์เป็นไฟล์ CSV สำรองไว้
    os.makedirs("data", exist_ok=True)
    output_csv = os.path.join("data", "comments_with_predictions.csv")
    df.drop(columns=["cleaned_text", "predicted_sentiment"]).to_csv(
        output_csv, index=False, encoding="utf-8-sig"
    )
    print(f" -> บันทึกผลลัพธ์ลงไฟล์ '{output_csv}' เรียบร้อย")

    # 5. อัปเดตผลลัพธ์กลับเข้าฐานข้อมูล MySQL
    if update_db:
        print("5. กำลังอัปเดตผล Sentiment กลับเข้าฐานข้อมูล MySQL ...")
        engine = get_engine()
        updated_count = 0
        with engine.begin() as conn:
            for _, row in df.iterrows():
                result = conn.execute(
                    text("""
                        UPDATE pilot_comments
                        SET sentiment = :sent
                        WHERE series_id = :sid AND comment_text = :txt
                    """),
                    {
                        "sent": row["final_sentiment"],
                        "sid": int(row["series_id"]),
                        "txt": str(row["comment_text"]),
                    },
                )
                updated_count += result.rowcount

        print(f"\nเสร็จสมบูรณ์! อัปเดตข้อมูลเข้า MySQL เรียบร้อยแล้ว ({updated_count} รายการ)")

    print("สรุปสัดส่วนผลลัพธ์ทั้งหมด:")
    print(df["final_sentiment"].value_counts())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Thai Sentiment Classification Pipeline for BL/GL Pilots")
    parser.add_argument(
        "--eval-only",
        action="store_true",
        help="ประเมินผลโมเดลและสร้างภาพ confusion_matrix.png โดยไม่เขียนทับ CSV หรือ MySQL",
    )
    parser.add_argument(
        "--no-db",
        action="store_true",
        help="บันทึกเฉพาะไฟล์ CSV โดยไม่อัปเดตฐานข้อมูล MySQL",
    )
    args = parser.parse_args()
    run_sentiment_pipeline(eval_only=args.eval_only, update_db=not args.no_db)
