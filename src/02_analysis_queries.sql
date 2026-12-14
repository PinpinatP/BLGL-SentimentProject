-- 1. ภาพรวมสัดส่วนความรู้สึกทั้งหมด (Overall Sentiment Distribution)
SELECT
    COALESCE(sentiment, 'Unlabeled') AS sentiment,
    COUNT(*) AS comment_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM pilot_comments
GROUP BY COALESCE(sentiment, 'Unlabeled')
ORDER BY comment_count DESC;


-- 2. เปรียบเทียบสัดส่วนความรู้สึกตามหมวดหมู่ BL vs GL
SELECT
    sp.category,
    COUNT(pc.comment_id) AS total_comments,
    SUM(CASE WHEN pc.sentiment = 'Positive' THEN 1 ELSE 0 END) AS positive_count,
    SUM(CASE WHEN pc.sentiment = 'Neutral'  THEN 1 ELSE 0 END) AS neutral_count,
    SUM(CASE WHEN pc.sentiment = 'Negative' THEN 1 ELSE 0 END) AS negative_count,
    ROUND(SUM(CASE WHEN pc.sentiment = 'Positive' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(pc.comment_id), 0), 2) AS positive_pct,
    ROUND(SUM(CASE WHEN pc.sentiment = 'Negative' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(pc.comment_id), 0), 2) AS negative_pct,
    COALESCE(SUM(pc.likes), 0) AS total_likes
FROM series_pilots sp
LEFT JOIN pilot_comments pc ON sp.series_id = pc.series_id
GROUP BY sp.category
ORDER BY total_comments DESC;


-- 3. สรุปผลความรู้สึกและการมีส่วนร่วม (Likes) แยกรายซีรีส์
SELECT
    sp.series_id,
    sp.category,
    TRIM(sp.series_title) AS series_title,
    COUNT(pc.comment_id) AS total_comments,
    SUM(CASE WHEN pc.sentiment = 'Positive' THEN 1 ELSE 0 END) AS positive_count,
    SUM(CASE WHEN pc.sentiment = 'Neutral'  THEN 1 ELSE 0 END) AS neutral_count,
    SUM(CASE WHEN pc.sentiment = 'Negative' THEN 1 ELSE 0 END) AS negative_count,
    ROUND(SUM(CASE WHEN pc.sentiment = 'Positive' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(pc.comment_id), 0), 2) AS positive_rate_pct,
    COALESCE(SUM(pc.likes), 0) AS total_likes,
    ROUND(COALESCE(AVG(pc.likes), 0), 2) AS avg_likes
FROM series_pilots sp
LEFT JOIN pilot_comments pc ON sp.series_id = pc.series_id
GROUP BY sp.series_id, sp.category, TRIM(sp.series_title)
ORDER BY total_comments DESC;


-- 4. ยอดไลก์เฉลี่ยและยอดไลก์รวมแยกตามกลุ่มความรู้สึก (Engagement by Sentiment)
SELECT
    COALESCE(sentiment, 'Unlabeled') AS sentiment,
    COUNT(*) AS total_comments,
    SUM(likes) AS total_likes,
    ROUND(AVG(likes), 2) AS avg_likes,
    MAX(likes) AS max_likes
FROM pilot_comments
GROUP BY COALESCE(sentiment, 'Unlabeled')
ORDER BY avg_likes DESC;


-- 5. คอมเมนต์ยอดนิยมสูงสุด 10 อันดับแรก (Top 10 Most-Liked Comments)
SELECT
    sp.category,
    TRIM(sp.series_title) AS series_title,
    pc.sentiment,
    pc.likes,
    pc.comment_text
FROM pilot_comments pc
JOIN series_pilots sp ON pc.series_id = sp.series_id
ORDER BY pc.likes DESC
LIMIT 10;


-- 6. คอมเมนต์เชิงลบ/ข้อเสนอแนะที่ได้รับยอดไลก์สูงสุด (High-Impact Negative Feedback)
SELECT
    sp.category,
    TRIM(sp.series_title) AS series_title,
    pc.likes,
    pc.comment_text
FROM pilot_comments pc
JOIN series_pilots sp ON pc.series_id = sp.series_id
WHERE pc.sentiment = 'Negative'
ORDER BY pc.likes DESC
LIMIT 15;


-- 7. ตรวจสอบคุณภาพข้อมูล (Data Quality Check: Missing Sentiment & Duplicates)
SELECT
    COUNT(*) AS total_rows,
    SUM(CASE WHEN sentiment IS NULL OR TRIM(sentiment) = '' THEN 1 ELSE 0 END) AS missing_sentiment_rows
FROM pilot_comments;

SELECT
    series_id,
    comment_text,
    COUNT(*) AS duplicate_count
FROM pilot_comments
GROUP BY series_id, comment_text
HAVING COUNT(*) > 1;
