# Benchmark Error Analysis

Total questions analyzed: 32

## 1. Accuracy by system

| System | Correct / Total | EX |
|---|---|---|
| baseline_v1 | 9 / 32 | 28.1% |
| sql_agent_starter | 4 / 32 | 12.5% |
| sql_agent_with_retry | 8 / 32 | 25.0% |

## 2. Error buckets per system

| Bucket | baseline_v1 | sql_agent_starter | sql_agent_with_retry |
| --- | --- | --- | --- |
| aggregation_mismatch | 3 | 4 | 5 |
| empty_result | 1 | 2 | 1 |
| join_mismatch | 10 | 11 | 10 |
| partial_overlap | 0 | 1 | 0 |
| schema_linking | 1 | 0 | 0 |
| semantic_other | 8 | 10 | 8 |

## 3. Retry impact

- Recoveries (starter wrong, retry right): **5**
- Losses (starter right, retry wrong): **1**
- Net retry contribution: **+4** correct answers

### 3a. Recoveries — what retry sửa được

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

#### Q120 [financial] [moderate]
**Question**: From Year 1995 to 2000, who are the accounts holders from 'east Bohemia'. State the account ID the frequency of statement issuance.

**Gold SQL**:
```sql
SELECT T1.account_id, T1.frequency FROM account AS T1 INNER JOIN district AS T2 ON T1.district_id = T2.district_id WHERE T2.A3 = 'east Bohemia' AND EXTRACT(YEAR FROM T1.date) BETWEEN 1995 AND 2000
```
**sql_agent_starter** ✗ (bucket: `join_mismatch`):
```sql
SELECT a.account_id, a.frequency, c.client_id, c.gender, c.birth_date, d.a3 AS district_name
FROM account a
JOIN district d ON d.district_id = a.district_id
JOIN disp di ON di.account_id = a.account_id AND di.type = 'OWNER'
JOIN client c ON c.client_id = di.client_id
WHERE d.a3 ILIKE '%east Bohemia%'
  AND a.date >= DATE '1995-01-01'
  AND a.date < DATE '2001-01-01'
ORDER BY a.account_id, c.client_id;
```
**sql_agent_with_retry** ✓ (bucket: `correct`):
```sql
SELECT a.account_id, a.frequency
FROM account a
JOIN district d ON a.district_id = d.district_id
JOIN disp di ON a.account_id = di.account_id
JOIN client c ON di.client_id = c.client_id
WHERE d.a3 = 'east Bohemia'
  AND a.date BETWEEN DATE '1995-01-01' AND DATE '2000-12-31'
  AND di.type = 'OWNER'
ORDER BY a.account_id;
```

---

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

## 4. Hard questions (18 all systems wrong)

Bucket distribution (using retry/starter as proxy):

- `join_mismatch`: 7
- `semantic_other`: 6
- `aggregation_mismatch`: 5

Sample hard questions:

- **[financial] [moderate]** How many male customers who are living in North Bohemia have average salary greater than 8000?
- **[financial] [challenging]** List out the account numbers of female clients who are oldest and has lowest average salary, calculate the gap between this lowest average salary with the highest average salary?
- **[financial] [challenging]** For the branch which located in the south Bohemia with biggest number of inhabitants, what is the percentage of the male clients?
- **[financial] [challenging]** For the client whose loan was approved first in 1993/7/5, what is the increase rate of his/her account balance from 1993/3/22 to 1998/12/27?
- **[financial] [moderate]** What is the percentage of loan amount that has been fully paid with no issue.
