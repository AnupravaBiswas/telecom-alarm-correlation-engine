# Power BI Dashboard Design

## Data Source

SQLite database: `data/telecom_alarm_rca.db`

Tables:

- `alarms`
- `correlated_alarms`
- `root_causes`

## Page 1: Overview

### KPI: Total Alarms

```sql
SELECT
    COUNT(*) AS total_alarms
FROM alarms;
```

### KPI: Critical Alarms

```sql
SELECT
    COUNT(*) AS critical_alarms
FROM alarms
WHERE Severity = 'Critical';
```

### KPI: Root Causes

```sql
SELECT
    COUNT(*) AS root_cause_count
FROM root_causes
WHERE Classification = 'Root Cause';
```

### KPI: Affected Sites

```sql
SELECT
    COUNT(DISTINCT Site_ID) AS affected_sites
FROM alarms;
```

### Bar Chart: Alarm Count by Severity

```sql
SELECT
    Severity,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Severity
ORDER BY alarm_count DESC;
```

### Donut Chart: Alarm Distribution by Region

```sql
SELECT
    Region,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Region
ORDER BY alarm_count DESC;
```

### Table: Latest Alarms

```sql
SELECT
    Timestamp,
    Site_ID,
    Technology,
    Alarm_Name,
    Severity,
    Vendor,
    Region
FROM alarms
ORDER BY Timestamp DESC
LIMIT 20;
```

## Page 2: Root Cause Analysis

### Bar Chart: Top 10 Root Causes

```sql
SELECT
    Alarm_Name,
    COUNT(*) AS root_cause_count
FROM root_causes
WHERE Classification = 'Root Cause'
GROUP BY Alarm_Name
ORDER BY root_cause_count DESC, Alarm_Name
LIMIT 10;
```

### Stacked Bar Chart: Root Cause Classification by Site

```sql
SELECT
    Site,
    Classification,
    COUNT(*) AS alarm_count
FROM root_causes
GROUP BY Site, Classification
ORDER BY Site, Classification;
```

### Matrix: Parent and Child Alarm Correlations

```sql
SELECT
    Parent_Alarm,
    Child_Alarm,
    COUNT(*) AS correlation_count
FROM correlated_alarms
GROUP BY Parent_Alarm, Child_Alarm
ORDER BY correlation_count DESC, Parent_Alarm, Child_Alarm;
```

### Table: Root Cause Events

```sql
SELECT
    Timestamp,
    Site,
    Alarm_Name,
    Severity,
    Classification
FROM root_causes
ORDER BY Timestamp DESC;
```

### KPI: Correlated Alarm Count

```sql
SELECT
    COUNT(*) AS correlated_alarm_count
FROM root_causes
WHERE Classification = 'Correlated Alarm';
```

## Page 3: Alarm Trend

### Line Chart: Daily Alarm Trend

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY DATE(Timestamp)
ORDER BY alarm_date;
```

### Line Chart: Daily Critical Alarm Trend

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    COUNT(*) AS critical_alarm_count
FROM alarms
WHERE Severity = 'Critical'
GROUP BY DATE(Timestamp)
ORDER BY alarm_date;
```

### Stacked Column Chart: Daily Alarm Trend by Severity

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    Severity,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY DATE(Timestamp), Severity
ORDER BY alarm_date, Severity;
```

### Heatmap: Alarm Volume by Day and Hour

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    STRFTIME('%H', Timestamp) AS alarm_hour,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY DATE(Timestamp), STRFTIME('%H', Timestamp)
ORDER BY alarm_date, alarm_hour;
```

### Area Chart: Root Cause Trend

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    COUNT(*) AS root_cause_count
FROM root_causes
WHERE Classification = 'Root Cause'
GROUP BY DATE(Timestamp)
ORDER BY alarm_date;
```

## Page 4: Site Health

### Table: Worst Performing Sites

```sql
SELECT
    Site_ID,
    COUNT(*) AS total_alarm_count,
    SUM(CASE WHEN Severity = 'Critical' THEN 1 ELSE 0 END) AS critical_alarm_count,
    COUNT(DISTINCT Alarm_Name) AS distinct_alarm_count,
    COUNT(DISTINCT DATE(Timestamp)) AS active_alarm_days
FROM alarms
GROUP BY Site_ID
ORDER BY critical_alarm_count DESC, total_alarm_count DESC, distinct_alarm_count DESC
LIMIT 20;
```

### Bar Chart: Critical Alarms by Site

```sql
SELECT
    Site_ID,
    COUNT(*) AS critical_alarm_count
FROM alarms
WHERE Severity = 'Critical'
GROUP BY Site_ID
ORDER BY critical_alarm_count DESC
LIMIT 15;
```

### Bar Chart: Root Causes by Site

```sql
SELECT
    Site,
    COUNT(*) AS root_cause_count
FROM root_causes
WHERE Classification = 'Root Cause'
GROUP BY Site
ORDER BY root_cause_count DESC
LIMIT 15;
```

### Matrix: Site by Alarm Name

```sql
SELECT
    Site_ID,
    Alarm_Name,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Site_ID, Alarm_Name
ORDER BY Site_ID, alarm_count DESC;
```

### Scatter Plot: Site Health Risk

```sql
SELECT
    Site_ID,
    COUNT(*) AS total_alarm_count,
    SUM(CASE WHEN Severity = 'Critical' THEN 1 ELSE 0 END) AS critical_alarm_count,
    COUNT(DISTINCT Alarm_Name) AS alarm_diversity
FROM alarms
GROUP BY Site_ID
ORDER BY critical_alarm_count DESC, total_alarm_count DESC;
```

## Page 5: Vendor Analysis

### Bar Chart: Vendor-wise Alarm Count

```sql
SELECT
    Vendor,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Vendor
ORDER BY alarm_count DESC, Vendor;
```

### Stacked Bar Chart: Vendor-wise Severity Count

```sql
SELECT
    Vendor,
    Severity,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Vendor, Severity
ORDER BY Vendor, Severity;
```

### Bar Chart: Vendor-wise Critical Alarms

```sql
SELECT
    Vendor,
    COUNT(*) AS critical_alarm_count
FROM alarms
WHERE Severity = 'Critical'
GROUP BY Vendor
ORDER BY critical_alarm_count DESC, Vendor;
```

### Matrix: Vendor by Alarm Name

```sql
SELECT
    Vendor,
    Alarm_Name,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Vendor, Alarm_Name
ORDER BY Vendor, alarm_count DESC;
```

### Line Chart: Vendor-wise Daily Alarm Trend

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    Vendor,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY DATE(Timestamp), Vendor
ORDER BY alarm_date, Vendor;
```

## Page 6: Technology Analysis

### Bar Chart: Technology-wise Alarm Count

```sql
SELECT
    Technology,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Technology
ORDER BY alarm_count DESC, Technology;
```

### Stacked Bar Chart: Technology-wise Severity Count

```sql
SELECT
    Technology,
    Severity,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Technology, Severity
ORDER BY Technology, Severity;
```

### Bar Chart: Technology-wise Critical Alarms

```sql
SELECT
    Technology,
    COUNT(*) AS critical_alarm_count
FROM alarms
WHERE Severity = 'Critical'
GROUP BY Technology
ORDER BY critical_alarm_count DESC, Technology;
```

### Matrix: Technology by Alarm Name

```sql
SELECT
    Technology,
    Alarm_Name,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY Technology, Alarm_Name
ORDER BY Technology, alarm_count DESC;
```

### Line Chart: Technology-wise Daily Alarm Trend

```sql
SELECT
    DATE(Timestamp) AS alarm_date,
    Technology,
    COUNT(*) AS alarm_count
FROM alarms
GROUP BY DATE(Timestamp), Technology
ORDER BY alarm_date, Technology;
```

## Recommended Global Filters

- Date range from `alarms.Timestamp`
- `Region`
- `Vendor`
- `Technology`
- `Severity`
- `Site_ID`
- `Alarm_Name`

## Recommended Layout

- Use KPI cards at the top of overview and analysis pages.
- Use trend visuals in the middle section for time-based pages.
- Use tables and matrices at the bottom for operational drill-down.
- Enable cross-filtering between region, vendor, technology, site, and alarm visuals.
