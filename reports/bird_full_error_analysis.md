# Benchmark Error Analysis

Total questions analyzed: 112

## 1. Accuracy by system

| System | Correct / Total | EX |
|---|---|---|
| baseline_v1 | 37 / 112 | 33.0% |
| sql_agent_starter | 28 / 112 | 25.0% |
| sql_agent_with_retry | 32 / 112 | 28.6% |

## 2. Error buckets per system

| Bucket | baseline_v1 | sql_agent_starter | sql_agent_with_retry |
| --- | --- | --- | --- |
| aggregation_mismatch | 4 | 8 | 10 |
| empty_result | 5 | 6 | 2 |
| join_mismatch | 19 | 15 | 17 |
| partial_overlap | 5 | 5 | 5 |
| schema_linking | 1 | 0 | 0 |
| semantic_other | 41 | 50 | 46 |

## 3. Retry impact

- Recoveries (starter wrong, retry right): **9**
- Losses (starter right, retry wrong): **5**
- Net retry contribution: **+4** correct answers

### 3a. Recoveries — what retry sửa được

#### Q12 [california_schools] [moderate]
**Question**: Among the schools with an SAT excellence rate of over 0.3, what is the highest eligible free rate for students aged 5-17?

**Gold SQL**:
```sql
SELECT MAX(CAST(T1."Free Meal Count (Ages 5-17)" AS REAL) / NULLIF(T1."Enrollment (Ages 5-17)", 0)) FROM frpm AS T1 INNER JOIN satscores AS T2 ON T1.CDSCode = T2.cds WHERE CAST(T2.NumGE1500 AS REAL) / NULLIF(T2.NumTstTakr, 0) > 0.3
```
**sql_agent_starter** ✗ (bucket: `join_mismatch`):
```sql
SELECT MAX(eligible_free_rate) AS highest_eligible_free_rate
FROM (
  SELECT (f."Free Meal Count (Ages 5-17)"::numeric / NULLIF(f."Enrollment (Ages 5-17)", 0)) AS eligible_free_rate
  FROM satscores s
  JOIN schools sch ON sch.cdscode = s.cds
  JOIN frpm f ON f.cdscode = sch.cdscode
  WHERE (s.numge1500::numeric / NULLIF(s.numtsttakr, 0)) > 0.3
) x;
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT MAX(f."Free Meal Count (Ages 5-17)" / NULLIF(f."Enrollment (Ages 5-17)", 0)) AS highest_eligible_free_rate
FROM schools sc
JOIN satscores s ON sc.cdscode = s.cds
JOIN frpm f ON sc.cdscode = f.cdscode
WHERE (s.numge1500::numeric / NULLIF(s.numtsttakr, 0)) > 0.3;
```

---

#### Q89 [financial] [moderate]
**Question**: How many accounts who choose issuance after transaction are staying in East Bohemia region?

**Gold SQL**:
```sql
SELECT COUNT(T2.account_id) FROM district AS T1 INNER JOIN account AS T2 ON T1.district_id = T2.district_id WHERE T1.A3 = 'east Bohemia' AND T2.frequency = 'POPLATEK PO OBRATU'
```
**sql_agent_starter** ✗ (bucket: `semantic_other`):
```sql
SELECT COUNT(DISTINCT a.account_id) AS account_count
FROM account a
JOIN district d ON a.district_id = d.district_id
WHERE d.a3 = 'East Bohemia'
  AND a.frequency = 'POPLATEK PO OBRATU';
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT COUNT(DISTINCT a.account_id) AS account_count
FROM account a
JOIN district d ON a.district_id = d.district_id
WHERE d.a3 = 'east Bohemia'
  AND a.frequency = 'POPLATEK PO OBRATU';
```

---

#### Q95 [financial] [moderate]
**Question**: List out the account numbers of clients who are youngest and have highest average salary?

**Gold SQL**:
```sql
SELECT T1.account_id FROM account AS T1 INNER JOIN disp AS T2 ON T1.account_id = T2.account_id INNER JOIN client AS T3 ON T2.client_id = T3.client_id INNER JOIN district AS T4 ON T4.district_id = T1.district_id WHERE T2.client_id = (SELECT client_id FROM client ORDER BY birth_date DESC NULLS LAST LIMIT 1) GROUP BY T4.A11, T1.account_id
```
**sql_agent_starter** ✗ (bucket: `empty_result`):
```sql
WITH youngest AS (
  SELECT MAX(birth_date) AS max_birth_date
  FROM client
), youngest_clients AS (
  SELECT client_id
  FROM client
  WHERE birth_date = (SELECT max_birth_date FROM youngest)
)
SELECT DISTINCT d.account_id
FROM disp d
JOIN youngest_clients yc ON yc.client_id = d.client_id
WHERE d.account_id IN (
  SELECT account_id
  FROM (
    SELECT account_id, AVG(amount) AS avg_salary
    FROM loan
    GROUP BY account_id
  ) x
  WHERE avg_salary = (
    SELECT MAX(avg_salary)
    FROM (...
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT a.account_id
FROM account a
JOIN disp d ON d.account_id = a.account_id
JOIN client c ON c.client_id = d.client_id
WHERE c.birth_date = (
  SELECT MAX(c2.birth_date)
  FROM client c2
  JOIN disp d2 ON d2.client_id = c2.client_id
)
GROUP BY a.account_id
HAVING AVG(c.birth_date::date - c.birth_date::date) IS NOT NULL;
```

---

#### Q100 [financial] [moderate]
**Question**: Among the account opened, how many female customers who were born before 1950 and stayed in Sokolov?

**Gold SQL**:
```sql
SELECT COUNT(T2.client_id) FROM district AS T1 INNER JOIN client AS T2 ON T1.district_id = T2.district_id WHERE T2.gender = 'F' AND TO_CHAR(CAST(T2.birth_date AS TIMESTAMP), 'YYYY') < '1950' AND T1.A2 = 'Sokolov'
```
**sql_agent_starter** ✗ (bucket: `join_mismatch`):
```sql
SELECT count(DISTINCT c.client_id) AS female_customer_count
FROM client c
JOIN disp d ON d.client_id = c.client_id
JOIN account a ON a.account_id = d.account_id
JOIN district dist ON dist.district_id = c.district_id
WHERE d.type = 'OWNER'
  AND c.gender = 'F'
  AND c.birth_date < DATE '1950-01-01'
  AND dist.a2 = 'Sokolov';
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT COUNT(DISTINCT c.client_id) AS female_customers_count
FROM client c
JOIN disp d ON d.client_id = c.client_id
JOIN account a ON a.account_id = d.account_id
JOIN district di ON di.district_id = c.district_id
WHERE c.gender = 'F'
  AND c.birth_date < DATE '1950-01-01'
  AND di.a2 = 'Sokolov';
```

---

#### Q119 [financial] [moderate]
**Question**: For accounts in 1993 with statement issued after transaction, list the account ID, district name and district region.

**Gold SQL**:
```sql
SELECT T1.account_id, T2.A2, T2.A3 FROM account AS T1 INNER JOIN district AS T2 ON T1.district_id = T2.district_id WHERE T1.frequency = 'POPLATEK PO OBRATU' AND EXTRACT(YEAR FROM T1.date) = 1993
```
**sql_agent_starter** ✗ (bucket: `aggregation_mismatch`):
```sql
SELECT a.account_id, d.a2 AS district_name, d.a3 AS district_region
FROM account a
JOIN district d ON a.district_id = d.district_id
JOIN trans t ON t.account_id = a.account_id
WHERE EXTRACT(YEAR FROM t.date) = 1993
  AND t.type = 'PRIJEM'
GROUP BY a.account_id, d.a2, d.a3
ORDER BY a.account_id;
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT a.account_id, d.a2 AS district_name, d.a3 AS district_region
FROM account a
JOIN district d ON d.district_id = a.district_id
WHERE a.date >= DATE '1993-01-01'
  AND a.date < DATE '1994-01-01'
  AND a.frequency = 'POPLATEK PO OBRATU'
ORDER BY a.account_id;
```

---

_(4 more recoveries omitted)_

### 3b. Losses — retry phá những câu starter đã đúng

#### Q137 [financial] [moderate]
**Question**: How many accounts have running contracts in Branch location 1?

**Gold SQL**:
```sql
SELECT COUNT(T1.account_id) FROM account AS T1 INNER JOIN district AS T2 ON T1.district_id = T2.district_id INNER JOIN loan AS T3 ON T1.account_id = T3.account_id WHERE T1.district_id = 1 AND (T3.status = 'C' OR T3.status = 'D')
```
**sql_agent_starter** ✓ (bucket: `correct`):
```sql
SELECT count(DISTINCT a.account_id) AS running_contract_accounts
FROM account a
JOIN loan l ON l.account_id = a.account_id
JOIN district d ON d.district_id = a.district_id
WHERE d.district_id = 1
  AND l.status IN ('C', 'D');
```
**sql_agent_with_retry** ✗ (bucket: `semantic_other`):
```sql
SELECT count(DISTINCT d.account_id) AS running_contract_accounts
FROM disp d
JOIN account a ON a.account_id = d.account_id
JOIN district dist ON dist.district_id = a.district_id
WHERE dist.a2 = '1'
  AND d.type = 'OWNER'
  AND EXISTS (
    SELECT 1
    FROM loan l
    WHERE l.account_id = a.account_id
      AND l.status IN ('C', 'D')
  );
```

---

#### Q868 [formula_1] [simple]
**Question**: Where is Malaysian Grand Prix held? Give the location coordinates.

**Gold SQL**:
```sql
SELECT DISTINCT T1.lat, T1.lng FROM circuits AS T1 INNER JOIN races AS T2 ON T2.circuitID = T1.circuitId WHERE T2.name = 'Malaysian Grand Prix'
```
**sql_agent_starter** ✓ (bucket: `correct`):
```sql
SELECT c.lat, c.lng
FROM races r
JOIN circuits c ON c.circuitid = r.circuitid
WHERE r.name = 'Malaysian Grand Prix'
LIMIT 1;
```
**sql_agent_with_retry** ✗ (bucket: `semantic_other`):
```sql
SELECT c.lat, c.lng
FROM races r
JOIN circuits c ON r.circuitid = c.circuitid
WHERE r.name = 'Malaysian Grand Prix';
```

---

#### Q880 [formula_1] [challenging]
**Question**: Paul di Resta was in the No. 853 race, what percent faster did he finish in the 853rd race than the next race for the fastest lap speed?

**Gold SQL**:
```sql
SELECT (SUM(CASE WHEN T2.raceId = 853 THEN T2.fastestLapSpeed::numeric ELSE 0 END) - SUM(CASE WHEN T2.raceId = 854 THEN T2.fastestLapSpeed::numeric ELSE 0 END)) * 100 / NULLIF(SUM(CASE WHEN T2.raceId = 853 THEN T2.fastestLapSpeed::numeric ELSE 0 END), 0) FROM drivers AS T1 INNER JOIN results AS T2 ON T2.driverId = T1.driverId WHERE T1.forename = 'Paul' AND T1.surname = 'di Resta'
```
**sql_agent_starter** ✓ (bucket: `correct`):
```sql
SELECT ((r853.fastestlapspeed::numeric - r854.fastestlapspeed::numeric) * 100.0 / r853.fastestlapspeed::numeric) AS percent_faster
FROM results r853
JOIN drivers d ON d.driverid = r853.driverid
JOIN results r854 ON r854.driverid = r853.driverid
WHERE d.forename = 'Paul'
  AND d.surname = 'di Resta'
  AND r853.raceid = 853
  AND r854.raceid = 854;
```
**sql_agent_with_retry** ✗ (bucket: `join_mismatch`):
```sql
SELECT ROUND(((r853.fastestlapspeed::numeric - r854.fastestlapspeed::numeric) * 100) / r853.fastestlapspeed::numeric, 2) AS percent_faster
FROM results r853
JOIN drivers d ON d.driverid = r853.driverid
JOIN results r854 ON r854.driverid = r853.driverid
WHERE d.forename = 'Paul'
  AND d.surname = 'di Resta'
  AND r853.raceid = 853
  AND r854.raceid = 854;
```

---

#### Q915 [formula_1] [simple]
**Question**: Which country is the oldest driver from?

**Gold SQL**:
```sql
SELECT nationality FROM drivers WHERE NOT dob IS NULL ORDER BY dob ASC NULLS FIRST LIMIT 1
```
**sql_agent_starter** ✓ (bucket: `correct`):
```sql
SELECT nationality AS country
FROM drivers
WHERE dob = (SELECT MIN(dob) FROM drivers)
ORDER BY nationality
LIMIT 1;
```
**sql_agent_with_retry** ✗ (bucket: `semantic_other`):
```sql
SELECT nationality AS country, forename, surname, dob
FROM drivers
WHERE dob = (SELECT MIN(dob) FROM drivers);
```

---

#### Q960 [formula_1] [moderate]
**Question**: What is the average of fastest lap speed in the 2009 Spanish Grand Prix race?

**Gold SQL**:
```sql
SELECT AVG(CAST(T1.fastestLapSpeed AS NUMERIC)) FROM results AS T1 INNER JOIN races AS T2 ON T1.raceId = T2.raceId WHERE T2.year = 2009 AND T2.name = 'Spanish Grand Prix'
```
**sql_agent_starter** ✓ (bucket: `correct`):
```sql
SELECT AVG(CAST(NULLIF(results.fastestlapspeed, '') AS numeric)) AS average_fastest_lap_speed
FROM results
JOIN races ON results.raceid = races.raceid
WHERE races.name = 'Spanish Grand Prix'
  AND races.year = 2009;
```
**sql_agent_with_retry** ✗ (bucket: `semantic_other`):
```sql
SELECT AVG(CAST(NULLIF(r.fastestlapspeed, '') AS double precision)) AS avg_fastest_lap_speed
FROM results r
JOIN races ra ON r.raceid = ra.raceid
WHERE ra.year = 2009 AND ra.name = 'Spanish Grand Prix';
```

---

## 4. Hard questions (59 all systems wrong)

Bucket distribution (using retry/starter as proxy):

- `semantic_other`: 34
- `join_mismatch`: 12
- `aggregation_mismatch`: 9
- `partial_overlap`: 3
- `empty_result`: 1

Sample hard questions:

- **[california_schools] [simple]** Rank schools by their average score in Writing where the score is greater than 499, showing their charter numbers.
- **[california_schools] [moderate]** List the names of schools with more than 30 difference in enrollements between K-12 and ages 5-17? Please also give the full street adress of the schools.
- **[california_schools] [moderate]** Give the names of the schools with the percent eligible for free meals in K-12 is more than 0.1 and test takers whose test score is greater than or equal to 1500?
- **[california_schools] [moderate]** Name schools in Riverside which the average of average math score for SAT is grater than 400, what is the funding type of these schools?
- **[california_schools] [moderate]** State the names and full communication address of high schools in Monterey which has more than 800 free or reduced price meals for ages 15-17?
