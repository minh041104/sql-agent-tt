# Faithfulness Check — Numerical citation analysis

**Source**: [analysis_bird_financial_ablation_v2.json](reports/analysis_bird_financial_ablation_v2.json)
**Dataset**: `bird_financial` (14 questions per condition)

**Method (Option A — deterministic post-hoc)**:

1. Extract distinct numbers (≥ 2 digits) from agent's `final_answer`.
2. Extract numbers from concatenated `tool_outputs[*].content` of the same turn.
3. Mark each answer-number MATCHED iff any tool-number matches verbatim or within ±1% (handles rounding).
4. `faithfulness = matched / total` per question; aggregate macro + micro per condition.

> Limitations: misses qualitative claims ("áp đảo", "xu hướng tăng"). For those, see future LLM-as-judge work.

## 1. Faithfulness per condition

| Condition | Macro avg | Micro avg | Matched / Total | Questions with answer numbers |
|---|---|---|---|---|
| `tools_off` | 60.5% | 54.8% | 63 / 115 | 14 / 14 |
| `tools_on` | 60.4% | 59.0% | 62 / 105 | 14 / 14 |
| `tools_on_few_shot` | 64.9% | 61.8% | 63 / 102 | 14 / 14 |

- **Macro avg**: trung bình faithfulness_score qua các câu (mỗi câu cân bằng).
- **Micro avg**: tổng matched / tổng numbers across all questions (câu có nhiều số ảnh hưởng nhiều).

## 2. Per-question faithfulness across conditions

| Q | expected | tools_off | tools_on | tools_on_few_shot |
|---|---|---|---|---|
| 1 | detect_anomalies | 75% (6/8) | 60% (3/5) | 50% (2/4) |
| 2 | detect_anomalies | 31% (4/13) | 33% (4/12) | 30% (3/10) |
| 3 | detect_anomalies | 86% (6/7) | 93% (13/14) | 100% (4/4) |
| 4 | detect_anomalies | 36% (5/14) | 14% (1/7) | 84% (16/19) |
| 5 | compare_periods | 50% (3/6) | 50% (2/4) | 75% (3/4) |
| 6 | compare_periods | 50% (4/8) | 25% (2/8) | 40% (6/15) |
| 7 | compare_periods | 43% (3/7) | 75% (6/8) | 67% (6/9) |
| 8 | compare_periods | 36% (5/14) | 80% (4/5) | 100% (1/1) |
| 9 | decompose_change | 0% (0/5) | 17% (1/6) | 33% (2/6) |
| 10 | decompose_change | 91% (10/11) | 70% (7/10) | 0% (0/3) |
| 11 | decompose_change | 100% (3/3) | 83% (5/6) | 86% (6/7) |
| 12 | detect_anomalies | 67% (8/12) | 62% (8/13) | 58% (7/12) |
| 13 | execute_sql_only | 100% (1/1) | 100% (1/1) | 100% (1/1) |
| 14 | execute_sql_only | 83% (5/6) | 83% (5/6) | 86% (6/7) |

## 3. Unmatched numbers per question (potential hallucinations)

Showing only questions with at least one unmatched number, grouped by condition.

### Condition `tools_off` — 12 câu có số không match

- **Q1** (expected `detect_anomalies`):
  - Unmatched (2): 87,400, 74,000
  - Matched (6/8) (75%)
- **Q2** (expected `detect_anomalies`):
  - Unmatched (9): 426,537, 590,820, 66,732, 210,654, 143,922, 428,784, 2,247, 164,283, 2.6
  - Matched (4/13) (31%)
- **Q3** (expected `detect_anomalies`):
  - Unmatched (1): 100
  - Matched (6/7) (86%)
- **Q4** (expected `detect_anomalies`):
  - Unmatched (9): 5.373, 574.3, 416, 10, 55.25, 1, 27.48, 2.744, 45
  - Matched (5/14) (36%)
- **Q5** (expected `compare_periods`):
  - Unmatched (3): 171,697,526, 22,853,536, 11
  - Matched (3/6) (50%)
- **Q6** (expected `compare_periods`):
  - Unmatched (4): 1.363, 1.139, 224, 68
  - Matched (4/8) (50%)
- **Q7** (expected `compare_periods`):
  - Unmatched (4): 3,822,216, 2,315,748, -37.7, 6,137,964
  - Matched (3/7) (43%)
- **Q8** (expected `compare_periods`):
  - Unmatched (9): 23.55, 9.447, 295, 3, 9.742, 13.65, 1.493, 86, 15.15
  - Matched (5/14) (36%)
- **Q9** (expected `decompose_change`):
  - Unmatched (5): 22,954,161, 124,483,196, 147,437,357, 76,840, 52,658
  - Matched (0/5) (0%)
- **Q10** (expected `decompose_change`):
  - Unmatched (1): 10.4
  - Matched (10/11) (91%)
- **Q12** (expected `detect_anomalies`):
  - Unmatched (4): 8.119e+04, 3.667e+04, 44,525, 3.47e+04
  - Matched (8/12) (67%)
- **Q14** (expected `execute_sql_only`):
  - Unmatched (1): 15
  - Matched (5/6) (83%)

### Condition `tools_on` — 13 câu có số không match

- **Q1** (expected `detect_anomalies`):
  - Unmatched (2): 87,400, 80,100
  - Matched (3/5) (60%)
- **Q2** (expected `detect_anomalies`):
  - Unmatched (8): 426,537, 66,732, 210,654, 143,922, 590,820, 164,283, 468,060, 566,640
  - Matched (4/12) (33%)
- **Q3** (expected `detect_anomalies`):
  - Unmatched (1): 9.5
  - Matched (13/14) (93%)
- **Q4** (expected `detect_anomalies`):
  - Unmatched (6): 5,373,574,293, 498,506,416, 481,881, 167,472,118, 108,619,633, 55,253,001
  - Matched (1/7) (14%)
- **Q5** (expected `compare_periods`):
  - Unmatched (2): 19,678, 1,000
  - Matched (2/4) (50%)
- **Q6** (expected `compare_periods`):
  - Unmatched (6): 7.547, 12.23, 14.44, 2.213, 4.681, 62
  - Matched (2/8) (25%)
- **Q7** (expected `compare_periods`):
  - Unmatched (2): 2,315,748, 6,821,328
  - Matched (6/8) (75%)
- **Q8** (expected `compare_periods`):
  - Unmatched (1): 1
  - Matched (4/5) (80%)
- **Q9** (expected `decompose_change`):
  - Unmatched (5): 147,437,357, 76,840, -76,840, 4,086,007, -52,658
  - Matched (1/6) (17%)
- **Q10** (expected `decompose_change`):
  - Unmatched (3): 98.8, 96.3, 11.4
  - Matched (7/10) (70%)
- **Q11** (expected `decompose_change`):
  - Unmatched (1): 88
  - Matched (5/6) (83%)
- **Q12** (expected `detect_anomalies`):
  - Unmatched (5): 8.119e+04, 7.991e+04, 7.927e+04, 75, 81
  - Matched (8/13) (62%)
- **Q14** (expected `execute_sql_only`):
  - Unmatched (1): 15
  - Matched (5/6) (83%)

### Condition `tools_on_few_shot` — 11 câu có số không match

- **Q1** (expected `detect_anomalies`):
  - Unmatched (2): 77.7, 87.4
  - Matched (2/4) (50%)
- **Q2** (expected `detect_anomalies`):
  - Unmatched (7): 426,537, 590,820, 566,640, 541,200, 66,732, 210,654, 143,922
  - Matched (3/10) (30%)
- **Q4** (expected `detect_anomalies`):
  - Unmatched (3): 15,230, 1,120, 13.6
  - Matched (16/19) (84%)
- **Q5** (expected `compare_periods`):
  - Unmatched (1): 19.68
  - Matched (3/4) (75%)
- **Q6** (expected `compare_periods`):
  - Unmatched (9): 1.679, 14.44, 2.751, 164, 7.547, 70, 12.23, 4.681, 18
  - Matched (6/15) (40%)
- **Q7** (expected `compare_periods`):
  - Unmatched (3): 2,315,748, 38, 6,821,328
  - Matched (6/9) (67%)
- **Q9** (expected `decompose_change`):
  - Unmatched (4): 147,437,357, -124,483,196, -52,658, 36,705
  - Matched (2/6) (33%)
- **Q10** (expected `decompose_change`):
  - Unmatched (3): 15,230, 1,120, 1,045
  - Matched (0/3) (0%)
- **Q11** (expected `decompose_change`):
  - Unmatched (1): 43
  - Matched (6/7) (86%)
- **Q12** (expected `detect_anomalies`):
  - Unmatched (5): 8.119e+04, 7.991e+04, 7.927e+04, 7.824e+04, 7.81e+04
  - Matched (7/12) (58%)
- **Q14** (expected `execute_sql_only`):
  - Unmatched (1): 15
  - Matched (6/7) (86%)

---

*Sinh tự động bởi `scripts/benchmark/faithfulness_check.py`. Chạy lại: `uv run python -m scripts.benchmark.faithfulness_check reports/analysis_bird_financial_ablation_v2.json`*
