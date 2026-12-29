"""Bảng thống kê thời gian (Bảng V), phân rã pha và ước tính ngoại suy.
Chạy: python table_stats.py  ->  tables/*.csv, tables/*.tex và in ra màn hình."""
import numpy as np
import pandas as pd
from common import load, by_n, TAB, PHASES

b, m = load()
auto, manual = by_n(b, m)

rows = []
for n in (1, 2, 3):
    a, mm = auto[n], manual[n]
    rows.append({
        "N": n,
        "manual_n": len(mm), "manual_mean": mm.mean(), "manual_std": mm.std(ddof=1),
        "manual_min": mm.min(), "manual_max": mm.max(),
        "auto_n": len(a), "auto_mean": a.mean(), "auto_std": a.std(ddof=1),
        "auto_min": a.min(), "auto_max": a.max(),
        "speedup": mm.mean() / a.mean(),
        "speedup_manual_runs3to5": mm.loc[3:].mean() / a.mean(),
    })
t = pd.DataFrame(rows).round(3)
t.to_csv(TAB / "table_time_stats.csv", index=False)
print("== Thống kê thời gian theo N (giây) ==")
print(t.to_string(index=False))

# phân rã pha (mỗi switch)
ph = b[PHASES + ["t_sw_total"]].agg(["mean", "std", "min", "max"]).T.round(4)
ph["share_%"] = (b[PHASES].mean() / b[PHASES].mean().sum() * 100).round(1).reindex(ph.index)
ph.to_csv(TAB / "table_phase_breakdown.csv")
print("\n== Phân rã các pha trên mỗi switch (giây) ==")
print(ph.to_string())

# tỷ lệ thành công, lỗi
print("\nPost-check PASS: %d/%d | tổng lỗi cú pháp: %d" % (
    (b.status == "PASS").sum(), len(b), b.syntax_errors.sum()))
print("Lỗi thủ công: %d/%d lần cấu hình switch" % (m.errors.sum(), len(m)))

# ước tính tuyến tính T = a + b*N từ 3 điểm trung bình (CHỈ LÀ ƯỚC TÍNH)
est = []
x = np.array([1, 2, 3])
for name, S in (("auto", auto), ("manual", manual)):
    y = np.array([S[n].mean() for n in x])
    k, a0 = np.polyfit(x, y, 1)
    est.append({"method": name, "slope_s_per_switch": k, "intercept_s": a0,
                "T_N10_s": a0 + 10 * k, "T_N20_s": a0 + 20 * k})
est = pd.DataFrame(est).round(2)
est.to_csv(TAB / "table_extrapolation.csv", index=False)
print("\n== Ước tính ngoại suy tuyến tính (chỉ 3 điểm đo, mang tính ước tính) ==")
print(est.to_string(index=False))

# ---- Khoảng tin cậy 95% và kiểm định Welch t (thủ công so với tự động) ----
from scipy import stats

def ci95(x):
    x = pd.Series(x).astype(float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean() - h, x.mean() + h

rows2 = []
for n in (1, 2, 3):
    a, mm = auto[n], manual[n]
    lo_m, hi_m = ci95(mm)
    lo_a, hi_a = ci95(a)
    tt = stats.ttest_ind(mm, a, equal_var=False)
    rows2.append({"N": n,
                  "manual_ci95_lo": lo_m, "manual_ci95_hi": hi_m,
                  "auto_ci95_lo": lo_a, "auto_ci95_hi": hi_a,
                  "welch_t": tt.statistic, "welch_p": tt.pvalue})
ci = pd.DataFrame(rows2)
ci.round(6).to_csv(TAB / "table_ci_ttest.csv", index=False)
print("\n== Khoảng tin cậy 95% và Welch t-test (thủ công so với tự động) ==")
print(ci.round(4).to_string(index=False))

# ---- Bảng LaTeX tiếng Việt cho report (ghi ra tables/bang_thoi_gian.tex) ----
def f(x, d=1):
    return ("%." + str(d) + "f") % x

lines = []
for r, c in zip(rows, rows2):
    n = r["N"]
    lines.append(
        f"{n} & {f(r['manual_mean'])} $\\pm$ {f(r['manual_std'])} & {f(r['auto_mean'], 2)} $\\pm$ {f(r['auto_std'], 2)} "
        f"& {f(r['speedup'])} \\\\ \\hline%"
    )
header = ("\\begin{tabular}{|c|c|c|c|}\n\\hline\n"
          "$N$ & Thủ công & Tự động & Tăng tốc (lần) \\\\ \\hline\n")
with open(TAB / "bang_thoi_gian.tex", "w", encoding="utf-8") as fh:
    fh.write(header + "\n".join(l.rstrip("%") for l in lines) + "\n\\end{tabular}\n")
print("\nĐã ghi tables/bang_thoi_gian.tex")
