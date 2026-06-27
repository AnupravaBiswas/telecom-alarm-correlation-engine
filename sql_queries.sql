-- Top 10 Root Causes
SELECT
    Alarm_Name,
    COUNT(*) AS root_cause_count
FROM root_causes
WHERE Classification = 'Root Cause'
GROUP BY Alarm_Name
ORDER BY root_cause_count DESC, Alarm_Name
LIMIT 10;

-- Most Frequent Alarm
SELECT
    Alarm_Name,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Alarm_Name
ORDER BY alarm_count DESC, Alarm_Name
LIMIT 1;

-- Critical Alarm Trend by Day
SELECT
    DATE(Timestamp) AS alarm_date,
    COUNT(*) AS critical_alarm_count
FROM alarms
WHERE Severity = 'Critical'
GROUP BY DATE(Timestamp)
ORDER BY alarm_date;

-- Vendor-wise Alarm Count
SELECT
    Vendor,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Vendor
ORDER BY alarm_count DESC, Vendor;

-- Technology-wise Alarm Count
SELECT
    Technology,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Technology
ORDER BY alarm_count DESC, Technology;

-- Region-wise Alarm Count
SELECT
    Region,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Region
ORDER BY alarm_count DESC, Region;

-- Worst Performing Sites
SELECT
    Site_ID,
    COUNT(*) AS total_alarm_count,
    SUM(CASE WHEN Severity = 'Critical' THEN 1 ELSE 0 END) AS critical_alarm_count,
    COUNT(DISTINCT Alarm_Name) AS distinct_alarm_count
FROM alarms
GROUP BY Site_ID
ORDER BY critical_alarm_count DESC, total_alarm_count DESC, distinct_alarm_count DESC
LIMIT 10;
