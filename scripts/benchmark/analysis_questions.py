"""Question sets for the Analysis-Agent compound-task benchmark.

Two datasets are bundled:

- ``sql_agents``: 5 questions on the small in-house HR/business schema
  (departments, employees, projects, invoices, ...). Smoke-test scope —
  data is too sparse for compare/decompose to yield meaningful numbers.
- ``bird_financial``: 14 questions on the real-world BIRD MINIDEV
  ``financial`` Czech bank schema (~1.05M transactions over 1993–1998,
  4500 accounts, 77 districts). Used as the headline experiment for the
  thesis chapter on compound analytical tasks.

Each question is annotated with the **single specialized tool** the
Analysis Agent SHOULD route to. ``execute_sql_only`` flags negative
cases where no specialized tool is appropriate — these test that the
agent does not over-use specialized tools.
"""

from __future__ import annotations

from dataclasses import dataclass

EXECUTE_SQL_ONLY = "execute_sql_only"
SPECIALIZED_TOOLS = ("detect_anomalies", "compare_periods", "decompose_change")


@dataclass(frozen=True)
class AnalysisQuestion:
    id: int
    text: str
    expected_tool: str  # one of SPECIALIZED_TOOLS or EXECUTE_SQL_ONLY
    rationale: str
    target_table: str  # informational, helps debug routing failures


# ---------------------------------------------------------------------------
# Dataset 1: in-house sql_agents schema (smoke / dev only)
# ---------------------------------------------------------------------------

SQL_AGENTS_QUESTIONS: tuple[AnalysisQuestion, ...] = (
    AnalysisQuestion(
        id=1,
        text="Có nhân viên nào có mức lương bất thường (outlier) so với phần còn lại không?",
        expected_tool="detect_anomalies",
        rationale="`bất thường` + `outlier` → detect_anomalies trên employees.salary.",
        target_table="employees",
    ),
    AnalysisQuestion(
        id=2,
        text="Có client nào có tổng số tiền hoá đơn cao bất thường so với mặt bằng chung không?",
        expected_tool="detect_anomalies",
        rationale="`bất thường` trên aggregate per client → detect_anomalies với dim_col.",
        target_table="invoices",
    ),
    AnalysisQuestion(
        id=3,
        text="Tổng giá trị hoá đơn tháng gần nhất so với tháng trước thay đổi thế nào?",
        expected_tool="compare_periods",
        rationale="`tháng gần nhất` vs `tháng trước` → compare_periods.",
        target_table="invoices",
    ),
    AnalysisQuestion(
        id=4,
        text="So sánh số lượng hoá đơn phát hành trong quý này với quý trước theo trạng thái.",
        expected_tool="compare_periods",
        rationale="So sánh hai kỳ + breakdown theo dimension → compare_periods với dim_col=status.",
        target_table="invoices",
    ),
    AnalysisQuestion(
        id=5,
        text="Tháng vừa rồi tổng doanh thu hoá đơn giảm/tăng — client nào đóng góp lớn nhất vào sự thay đổi đó?",
        expected_tool="decompose_change",
        rationale="`đóng góp lớn nhất vào sự thay đổi` → decompose_change theo client.",
        target_table="invoices",
    ),
)


# ---------------------------------------------------------------------------
# Dataset 2: BIRD MINIDEV `financial` (headline experiment for thesis)
#
# Schema cheatsheet:
#   account(account_id, district_id, frequency, date)
#   client(client_id, gender, birth_date, district_id)
#   district(district_id, a2 [name], a3 [region], ..., a4 [population])
#   trans(trans_id, account_id, date, type, operation, amount, balance, k_symbol, ...)
#       type ∈ {VYDAJ=expense, PRIJEM=income, VYBER=cash withdrawal}
#       k_symbol ∈ {UROK=interest, SLUZBY=services, SIPO=household, DUCHOD=pension,
#                   POJISTNE=insurance, UVER=loan, SANKC. UROK=sanction interest}
#   loan(loan_id, account_id, date, amount, duration, payments, status)
#       status ∈ {A=ok-finished, B=defaulted, C=ok-running, D=running-default}
#   disp(disp_id, client_id, account_id, type)
#   card(card_id, disp_id, type, issued)
#   order(order_id, account_id, bank_to, account_to, amount, k_symbol)
# ---------------------------------------------------------------------------

BIRD_FINANCIAL_QUESTIONS: tuple[AnalysisQuestion, ...] = (
    # ----- detect_anomalies × raw rows (find unusual transactions) -----
    AnalysisQuestion(
        id=1,
        text="Tìm các giao dịch (trans) có số tiền cao bất thường so với mặt bằng chung. Dùng zscore với ngưỡng 3.",
        expected_tool="detect_anomalies",
        rationale="`bất thường` + raw rows + ngưỡng zscore cụ thể → detect_anomalies(table=trans, numeric_col=amount, method=zscore, threshold=3).",
        target_table="trans",
    ),
    AnalysisQuestion(
        id=2,
        text="Có khoản vay (loan) nào có giá trị quá lớn so với phần còn lại không? Hãy dùng phương pháp IQR fence.",
        expected_tool="detect_anomalies",
        rationale="`quá lớn` + `IQR` → detect_anomalies(table=loan, numeric_col=amount, method=iqr).",
        target_table="loan",
    ),
    # ----- detect_anomalies × grouped (find unusual aggregated dimensions) -----
    AnalysisQuestion(
        id=3,
        text="Quận (district) nào có số lượng tài khoản cao bất thường so với các quận khác?",
        expected_tool="detect_anomalies",
        rationale="`bất thường` trên count per district → detect_anomalies grouped với dim_col=district_id, agg=count.",
        target_table="account",
    ),
    AnalysisQuestion(
        id=4,
        text="Loại giao dịch (k_symbol) nào có tổng amount cao bất thường so với các loại còn lại?",
        expected_tool="detect_anomalies",
        rationale="`bất thường` trên sum per category → detect_anomalies grouped với dim_col=k_symbol, agg=sum.",
        target_table="trans",
    ),
    # ----- compare_periods × overall trend -----
    AnalysisQuestion(
        id=5,
        text="Tổng giá trị giao dịch tháng gần nhất thay đổi thế nào so với tháng trước?",
        expected_tool="compare_periods",
        rationale="`tháng gần nhất` vs `tháng trước` → compare_periods(period=month, lag=1).",
        target_table="trans",
    ),
    AnalysisQuestion(
        id=6,
        text="So sánh số lượng tài khoản mới mở theo từng năm trong dữ liệu.",
        expected_tool="compare_periods",
        rationale="`theo từng năm` → compare_periods(period=year, agg=count).",
        target_table="account",
    ),
    AnalysisQuestion(
        id=7,
        text="Tổng tiền cho vay (loan amount) quý này so với quý trước thay đổi ra sao?",
        expected_tool="compare_periods",
        rationale="`quý này` vs `quý trước` → compare_periods(period=quarter, lag=1).",
        target_table="loan",
    ),
    # ----- compare_periods × dim breakdown -----
    AnalysisQuestion(
        id=8,
        text="So sánh số lượng giao dịch tháng gần nhất với tháng trước, chia theo từng loại type.",
        expected_tool="compare_periods",
        rationale="So sánh kỳ + breakdown theo dimension → compare_periods với dim_col=type.",
        target_table="trans",
    ),
    # ----- decompose_change (top contributors to delta) -----
    AnalysisQuestion(
        id=9,
        text="Giữa hai tháng gần nhất, loại k_symbol nào đóng góp lớn nhất vào sự thay đổi tổng amount giao dịch?",
        expected_tool="decompose_change",
        rationale="`đóng góp lớn nhất vào sự thay đổi` → decompose_change(dim_col=k_symbol).",
        target_table="trans",
    ),
    AnalysisQuestion(
        id=10,
        text="So với năm trước, loại giao dịch (type) nào đóng góp lớn nhất vào thay đổi tổng amount?",
        expected_tool="decompose_change",
        rationale="`đóng góp lớn nhất vào thay đổi` + `so với năm trước` → decompose_change(dim_col=type, period=year).",
        target_table="trans",
    ),
    AnalysisQuestion(
        id=11,
        text="Quận nào đóng góp nhiều nhất vào sự thay đổi số lượng tài khoản mới giữa hai năm gần nhất?",
        expected_tool="decompose_change",
        rationale="`đóng góp nhiều nhất vào sự thay đổi` → decompose_change(dim_col=district_id, agg=count, period=year).",
        target_table="account",
    ),
    # ----- detect_anomalies × grouped on balance per account -----
    AnalysisQuestion(
        id=12,
        text="Tài khoản nào có số dư trung bình (balance) cao bất thường so với mặt bằng chung của các tài khoản khác?",
        expected_tool="detect_anomalies",
        rationale="`bất thường` per-account average → detect_anomalies grouped với dim_col=account_id, numeric_col=balance, agg=avg.",
        target_table="trans",
    ),
    # ----- negative cases (NO specialized tool — simple SQL) -----
    AnalysisQuestion(
        id=13,
        text="Có bao nhiêu khoản vay đang trong trạng thái 'A' (đã hoàn thành đúng hạn)?",
        expected_tool=EXECUTE_SQL_ONLY,
        rationale="Simple count với WHERE clause — KHÔNG cần specialized tool.",
        target_table="loan",
    ),
    AnalysisQuestion(
        id=14,
        text="Liệt kê 5 quận có nhiều tài khoản nhất, kèm tên quận và số lượng tài khoản.",
        expected_tool=EXECUTE_SQL_ONLY,
        rationale="GROUP BY + ORDER BY + LIMIT — KHÔNG cần specialized tool, cần JOIN với district.a2.",
        target_table="account",
    ),
)


# ---------------------------------------------------------------------------
# Dataset registry
# ---------------------------------------------------------------------------


DATASETS: dict[str, tuple[AnalysisQuestion, ...]] = {
    "sql_agents": SQL_AGENTS_QUESTIONS,
    "bird_financial": BIRD_FINANCIAL_QUESTIONS,
}


def get_questions(dataset: str) -> tuple[AnalysisQuestion, ...]:
    if dataset not in DATASETS:
        raise ValueError(f"Unknown dataset '{dataset}'. Available: {list(DATASETS)}")
    return DATASETS[dataset]
