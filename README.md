# BL & GL Series Pilot Sentiment Analysis

![Power BI Dashboard](images/dashboard_preview.png)

## About This Project
A sentiment analysis project that analyzes Thai audience comments on YouTube. The workflow extracts comments into a MySQL database, classifies sentiment (`Positive` / `Neutral` / `Negative`) using Thai NLP and Machine Learning, and visualizes the insights in an interactive Power BI dashboard.

## Scope & Dataset
Thai comments collected from 6 Official Pilot videos of BL (Boys' Love) and GL (Girls' Love) series, totaling 981 comments:
- **BL:** Still Holding Up Like The Moon, The Scent of Sorrow, The HALO
- **GL:** Love's Echoes, Starlight Girl, Juliet & Juliet

## Tools & Technologies
- **Programming Language:** Python
- **ETL & Data Processing:** `youtube-comment-downloader`, `pandas`, `python-dotenv`
- **Database:** MySQL, `SQLAlchemy`, `PyMySQL`
- **Thai NLP & Machine Learning:** `PyThaiNLP`, `scikit-learn` (TF-IDF & Logistic Regression)
- **Data Visualization:** Power BI Desktop, `matplotlib`, `seaborn`

## Author
Pinpinat Khemthong

---

# การวิเคราะห์ความรู้สึกจากคอมเมนต์คลิป Pilot ซีรีส์ BL & GL

## โปรเจกต์นี้คืออะไร
โปรเจกต์วิเคราะห์ความรู้สึก (Sentiment Analysis) ของผู้ชมจากความคิดเห็นภาษาไทยบน YouTube โดยดึงข้อมูลคอมเมนต์มาจัดเก็บในฐานข้อมูล MySQL วิเคราะห์และจำแนกความรู้สึก (`Positive` / `Neutral` / `Negative`) ด้วย Thai NLP และ Machine Learning จากนั้นนำผลลัพธ์มาสร้างรายงานภาพรวมบน Power BI Dashboard

## ทำกับอะไร
วิเคราะห์ความคิดเห็นภาษาไทยจากคลิป Official Pilot ซีรีส์วาย (BL) และแซฟฟิก (GL) จำนวน 6 เรื่อง รวมทั้งหมด 981 คอมเมนต์:
- **BL:** Still Holding Up Like The Moon, The Scent of Sorrow, The HALO
- **GL:** Love's Echoes, Starlight Girl, Juliet & Juliet

## เครื่องมือที่ใช้
- **ภาษาโปรแกรม:** Python
- **การดึงและจัดการข้อมูล (ETL):** `youtube-comment-downloader`, `pandas`, `python-dotenv`
- **ฐานข้อมูล:** MySQL, `SQLAlchemy`, `PyMySQL`
- **Thai NLP & Machine Learning:** `PyThaiNLP`, `scikit-learn` (TF-IDF & Logistic Regression)
- **การแสดงผลข้อมูล (Visualization):** Power BI Desktop, `matplotlib`, `seaborn`

## ผู้จัดทำ
Pinpinat Khemthong
