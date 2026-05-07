import time
import datetime
from core.test_case import TestResult

_HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>雷达自动化测试报告</title>
<style>
body{font-family:'Segoe UI',Arial,sans-serif;background:#f5f6fa;margin:0;padding:20px;color:#2c3e50}
.header{background:linear-gradient(135deg,#2c3e50,#3498db);color:white;padding:30px;border-radius:12px;margin-bottom:20px}
.header h1{margin:0 0 10px;font-size:28px}
.header .meta{opacity:0.85;font-size:14px}
.summary{display:flex;gap:16px;margin-bottom:20px}
.card{flex:1;background:white;border-radius:10px;padding:20px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,0.08)}
.card .num{font-size:42px;font-weight:700}
.card .label{color:#7f8c8d;margin-top:5px;font-size:14px}
.card.pass .num{color:#27ae60}
.card.fail .num{color:#e74c3c}
.card.error .num{color:#e67e22}
.card.skip .num{color:#95a5a6}
.card.rate .num{color:#3498db}
.result-table{background:white;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.08);margin-bottom:20px}
.result-table table{width:100%;border-collapse:collapse}
.result-table th{background:#34495e;color:white;padding:12px 16px;text-align:left;font-weight:500}
.result-table td{padding:12px 16px;border-bottom:1px solid #ecf0f1}
.result-table tr:hover{background:#f8f9fa}
.badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:600}
.badge.p0{background:#e74c3c;color:white}
.badge.p1{background:#e67e22;color:white}
.badge.p2{background:#3498db;color:white}
.badge.pass{background:#27ae60;color:white}
.badge.fail{background:#e74c3c;color:white}
.badge.error{background:#e67e22;color:white}
.badge.skip{background:#95a5a6;color:white}
.detail-row{cursor:pointer}
.detail-row:hover{background:#eaf2f8}
.error-block{background:#fdf2f2;border-left:3px solid #e74c3c;padding:12px;margin:8px 0;font-family:monospace;font-size:12px;white-space:pre-wrap;max-height:200px;overflow-y:auto}
.footer{text-align:center;color:#95a5a6;font-size:12px;margin-top:20px}
</style>
</head>
<body>
<div class="header">
<h1>毫米波雷达自动化测试报告</h1>
<div class="meta">生成时间: {report_time} | 测试耗时: {total_duration:.1f}s</div>
</div>
<div class="summary">
<div class="card"><div class="num">{total}</div><div class="label">总用例数</div></div>
<div class="card pass"><div class="num">{passed}</div><div class="label">通过</div></div>
<div class="card fail"><div class="num">{failed}</div><div class="label">失败</div></div>
<div class="card error"><div class="num">{errors}</div><div class="label">错误</div></div>
<div class="card skip"><div class="num">{skipped}</div><div class="label">跳过</div></div>
<div class="card rate"><div class="num">{pass_rate:.1f}%</div><div class="label">通过率</div></div>
</div>
<div class="result-table">
<table>
<thead><tr>
<th>#</th><th>优先级</th><th>用例名称</th><th>说明</th><th>结果</th><th>耗时(ms)</th>
</tr></thead>
<tbody>
{table_rows}
</tbody>
</table>
</div>
<div class="footer">
雷达自动化测试框架 &copy; 2025 | 报告由系统自动生成
</div>
</body>
</html>
"""

_PRIORITY_LABEL = {"P0": "P0", "P1": "P1", "P2": "P2"}


class ResultCollector:
    def __init__(self):
        self.results = []
        self.start_time = None
        self.end_time = None

    def start(self):
        self.start_time = time.time()

    def add(self, test_case):
        priority_name = test_case.__class__.priority.name
        name = test_case.__class__.get_name()
        desc = test_case.__class__.get_description()
        self.results.append({
            "priority": priority_name,
            "name": name,
            "description": desc.strip()[:120] if desc else "",
            "result": test_case.result,
            "error_msg": test_case.error_msg,
            "duration_ms": test_case.duration_ms,
        })

    def end(self):
        self.end_time = time.time()

    def _count_by(self, result_type):
        return sum(1 for r in self.results if r["result"] == result_type)

    def generate_html(self, output_path):
        total = len(self.results)
        passed = self._count_by(TestResult.PASS)
        failed = self._count_by(TestResult.FAIL)
        errors = self._count_by(TestResult.ERROR)
        skipped = self._count_by(TestResult.SKIP)
        pass_rate = (passed / total * 100) if total > 0 else 0
        total_duration = (self.end_time - self.start_time) if self.end_time else 0

        rows = []
        for i, r in enumerate(self.results, 1):
            result_class = r["result"].value.lower()
            detail_html = ""
            if r["error_msg"]:
                escaped = r["error_msg"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                detail_html = f'<tr><td colspan="6"><div class="error-block">{escaped}</div></td></tr>'
            rows.append(f"""
<tr class="detail-row">
<td>{i}</td>
<td><span class="badge {r['priority'].lower()}">{r['priority']}</span></td>
<td>{r['name']}</td>
<td>{r['description']}</td>
<td><span class="badge {result_class}">{r['result'].value}</span></td>
<td>{r['duration_ms']:.0f}</td>
</tr>
{detail_html}
""")

        html = _HTML_TEMPLATE.format(
            report_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total_duration=total_duration,
            total=total,
            passed=passed,
            failed=failed,
            errors=errors,
            skipped=skipped,
            pass_rate=pass_rate,
            table_rows="".join(rows),
        )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        return output_path

    def print_console_summary(self):
        total = len(self.results)
        passed = self._count_by(TestResult.PASS)
        failed = self._count_by(TestResult.FAIL)
        errors = self._count_by(TestResult.ERROR)
        skipped = self._count_by(TestResult.SKIP)
        pass_rate = (passed / total * 100) if total > 0 else 0

        print("\n" + "=" * 70)
        print(f"  测试结果汇总")
        print("=" * 70)
        print(f"  总计: {total}  |  通过: {passed}  |  失败: {failed}  |  错误: {errors}  |  跳过: {skipped}")
        print(f"  通过率: {pass_rate:.1f}%")
        print("-" * 70)
        for i, r in enumerate(self.results, 1):
            status = r["result"].value
            icon = "OK" if status == "PASS" else ("FAIL" if status == "FAIL" else ("ERR" if status == "ERROR" else "SKIP"))
            name = r["name"]
            print(f"  [{i:02d}] [{icon:4s}] [{r['priority']}] {name}")
            if r["error_msg"] and status != "PASS":
                msg = r["error_msg"].split("\n")[0][:100]
                print(f"       原因: {msg}")
        print("=" * 70)
