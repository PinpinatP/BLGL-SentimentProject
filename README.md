# BL & GL Series Pilot Sentiment Analysis

![Power BI Dashboard](images/dashboard_preview.png)

## About This Project

A sentiment analysis and end-to-end data pipeline project built on Thai YouTube audience comments for BL and GL series pilots. The workflow extracts comments into a MySQL database, classifies viewer sentiment (`Positive` / `Neutral` / `Negative`) using Thai NLP and Machine Learning, analyzes engagement via SQL, and visualizes the insights in an interactive Power BI dashboard.

## What Was Done

Analyzed Thai YouTube comments from **6 Official Pilot** videos across BL (*Still Holding Up Like The Moon*, *The Scent of Sorrow*, *The HALO*) and GL (*Love's Echoes*, *Starlight Girl*, *Juliet & Juliet*), totaling **981** cleaned comments and **13,991** likes:

- **ETL & Database Design:** Extracted Thai comments and like counts with `youtube-comment-downloader`, filtered non-Thai and duplicate entries, and loaded the data into normalized MySQL tables (`series_pilots`, `pilot_comments`).
- **Thai NLP & Sentiment Modeling:** Preprocessed text using `PyThaiNLP` (`newmm` tokenizer while preserving negation and sentiment keywords) and trained a TF-IDF (1–2 n-grams) + class-balanced Logistic Regression classifier on **115** manually labeled comments with a stratified 80/20 split (**56.52%** test accuracy) to classify all remaining comments and sync predictions back to MySQL.
- **SQL Analysis & Dashboard:** Queried sentiment and engagement metrics in MySQL and built an interactive Power BI dashboard — finding **45.87%** Neutral (450), **45.67%** Positive (448), and **8.46%** Negative (83) overall, with GL reaching **50.82%** positive sentiment vs. **45.33%** for BL (led by *Love's Echoes* at **64.29%** and *The Scent of Sorrow* at **53.75%**).

## Tools & Technologies

- **Programming Language:** Python
- **ETL & Data Processing:** `youtube-comment-downloader`, `pandas`, `python-dotenv`
- **Database & SQL:** MySQL, `SQLAlchemy`, `PyMySQL`
- **Thai NLP & Machine Learning:** `PyThaiNLP`, `scikit-learn` (TF-IDF, Logistic Regression, Stratified Split)
- **Data Visualization:** Power BI Desktop, `matplotlib`, `seaborn`

## Author

Pinpinat Khemthong

---

# การวิเคราะห์ความรู้สึกจากคอมเมนต์คลิป Pilot ซีรีส์ BL & GL

## โปรเจกต์นี้คืออะไร

โปรเจกต์วิเคราะห์ความรู้สึก (Sentiment Analysis) และสร้างไปป์ไลน์ข้อมูลแบบครบวงจรจากความคิดเห็นผู้ชมภาษาไทยบน YouTube สำหรับคลิป Pilot ซีรีส์ BL และ GL โดยเริ่มจากการดึงข้อมูลคอมเมนต์มาจัดเก็บในฐานข้อมูล MySQL จำแนกความรู้สึก (`Positive` / `Neutral` / `Negative`) ด้วย Thai NLP และ Machine Learning วิเคราะห์การมีส่วนร่วมด้วย SQL และนำผลลัพธ์มาสร้างรายงานเชิงโต้ตอบบน Power BI Dashboard

## สิ่งที่ทำในโปรเจกต์

วิเคราะห์ความคิดเห็นภาษาไทยจากคลิป **Official Pilot จำนวน 6 เรื่อง** แบ่งเป็นซีรีส์ BL (*Still Holding Up Like The Moon*, *The Scent of Sorrow*, *The HALO*) และ GL (*Love's Echoes*, *Starlight Girl*, *Juliet & Juliet*) รวมทั้งหมด **981** คอมเมนต์ และ **13,991** ยอดไลก์:

- **การดึงข้อมูลและออกแบบฐานข้อมูล (ETL & MySQL):** ดึงข้อความคอมเมนต์และยอดไลก์ด้วย `youtube-comment-downloader` คัดกรองเฉพาะข้อความภาษาไทยและตัดข้อมูลซ้ำ พร้อมจัดเก็บลงฐานข้อมูล MySQL แบบแยกตาราง (`series_pilots`, `pilot_comments`)
- **การประมวลผลภาษาไทยและสร้างโมเดล (Thai NLP & ML):** ตัดคำภาษาไทยด้วย `PyThaiNLP` (engine `newmm` โดยยังคงคำปฏิเสธและคำบอกระดับความรู้สึกไว้) และเทรนโมเดล TF-IDF (1–2 n-grams) ร่วมกับ Logistic Regression แบบถ่วงน้ำหนักคลาส จากข้อมูลที่ติดป้ายกำกับเอง **115** คอมเมนต์ ด้วยการแบ่งข้อมูลแบบ Stratified 80/20 (**Accuracy = 56.52%**) เพื่อทำนายคอมเมนต์ที่เหลือทั้งหมดและอัปเดตผลกลับเข้า MySQL
- **การวิเคราะห์ด้วย SQL และสร้างแดชบอร์ด:** วิเคราะห์สัดส่วนความรู้สึกและยอดไลก์ด้วยคำสั่ง SQL พร้อมสร้างรายงานบน Power BI Dashboard พบสัดส่วนภาพรวมเป็น Neutral **45.87%** (450), Positive **45.67%** (448) และ Negative **8.46%** (83) โดยกลุ่ม GL มีสัดส่วนเชิงบวก **50.82%** เทียบกับ BL ที่ **45.33%** (สูงสุดคือ *Love's Echoes* **64.29%** และ *The Scent of Sorrow* **53.75%**)

## เครื่องมือที่ใช้

- **ภาษาโปรแกรม:** Python
- **การดึงและจัดการข้อมูล (ETL):** `youtube-comment-downloader`, `pandas`, `python-dotenv`
- **ฐานข้อมูลและ SQL:** MySQL, `SQLAlchemy`, `PyMySQL`
- **Thai NLP & Machine Learning:** `PyThaiNLP`, `scikit-learn` (TF-IDF, Logistic Regression, Stratified Split)
- **การแสดงผลข้อมูล (Visualization):** Power BI Desktop, `matplotlib`, `seaborn`

## ผู้จัดทำ

ปิ่นปินัทธ์ เข็มทอง
