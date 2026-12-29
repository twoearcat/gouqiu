import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_site import render_site  # noqa: E402
from site_data import build_page_data  # noqa: E402


def sample_bundle(group_name="🏆 狗球求求球杯"):
    report = {
        "summary": {
            "群": group_name,
            "群成员数": 20,
            "发起接龙总数": 1,
            "原生接龙": 1,
            "手动接龙": 0,
            "成团场次(满10人)": 1,
            "成团占比": 1.0,
            "累计接龙人次(含取消)": 12,
            "最终有效接龙人次": 11,
            "历史总峰值人次": 11,
            "鸽子总次数": 1,
            "鸽子涉及场次": 1,
            "鸽子率": 0.08,
            "平均响应率": 0.55,
            "平均成团率(满10人)": 1.0,
            "响应时间中位数(秒)": 90,
            "响应时间平均(秒)": 120,
        },
        "rankings": {
            "球头榜(发起次数)": [{"名字": "车头", "次数": 1}],
            "铁人榜(最终留存)": [
                {"名字": "铁人", "最终留存": 1, "报名总次数": 1}
            ],
            "秒接榜(最快前3均值,≥3场)": {
                "最快": [{
                    "名字": "快",
                    "最快前3均值(秒)": 3,
                    "最快纪录(秒)": 2,
                    "闪电次数(≤3分钟)": 1,
                    "响应场次": 3,
                    "总中位(秒)": 5,
                }],
                "最慢": [{
                    "名字": "慢",
                    "总中位(秒)": 3600,
                    "响应场次": 3,
                }],
            },
            "鸽子榜(接龙后取消)": [{
                "名字": "鸽友",
                "鸽子次数": 1,
                "场次": ["12-01"],
            }],
        },
        "events": [{
            "desc": "周末球局",
            "organizer": "车头",
            "first_snap": 1764547200,
            "最终人数": 10,
            "peak": 11,
            "鸽子数": 1,
            "full": True,
            "鸽子": ["鸽友"],
            "响应时间中位数(秒)": 90,
        }],
    }
    return {
        "report_text": "完整文本",
        "report_json": json.dumps(report, ensure_ascii=False),
    }


class SiteBuildTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(
            (ROOT / "site.config.json").read_text(encoding="utf-8")
        )
        self.template = (ROOT / "src" / "dashboard.template.html").read_text(
            encoding="utf-8"
        )
        self.page_data = build_page_data(
            sample_bundle(), "2026-12-01", "2026-12-31"
        )

    def test_public_page_removes_management_controls_and_adds_annual_iframe(self):
        html = render_site(self.template, self.page_data, self.config)
        forbidden = (
            'id="dashboardActionBar"',
            'id="copyReportBtn"',
            'id="copyJsonBtn"',
            'id="returnGroupBtn"',
            'id="exportHtmlBtn"',
            'id="onlineWaitOverlay"',
            "复制统计文本",
            "复制 JSON",
            "返回选群",
            "导出 HTML",
        )
        for token in forbidden:
            self.assertNotIn(token, html)
        self.assertIn('id="openAnnualReportBtn"', html)
        self.assertIn('id="annualReportDialog"', html)
        self.assertIn('id="annualReportFrame"', html)
        self.assertIn('data-src="annual-report/index.html"', html)

    def test_public_page_rejects_another_group(self):
        other_group = build_page_data(
            sample_bundle("🏆 别的群"),
            "2026-12-01",
            "2026-12-31",
        )
        with self.assertRaisesRegex(ValueError, "只允许发布"):
            render_site(self.template, other_group, self.config)

    def test_committed_page_matches_current_data_and_config(self):
        committed = (ROOT / "index.html").read_text(encoding="utf-8")
        data = json.loads(
            (ROOT / "data" / "dashboard-data.json").read_text(encoding="utf-8")
        )
        expected = render_site(self.template, data, self.config)
        self.assertEqual(committed, expected)

    def test_annual_report_uses_reconciled_statistics(self):
        annual_report = (
            ROOT / "annual-report" / "index.html"
        ).read_text(encoding="utf-8")
        corrected_values = (
            '<div class="ct-val">22,076</div>',
            '<div class="sw-time">77<small>秒</small></div>',
            '<div class="sw-time">73<small>分钟</small></div>',
            '<div class="ha-metric">1,614 条</div>',
            '<div class="ha-metric">495 张</div>',
            "<span>发言 <b>1511</b></span>",
            "<span>发言 <b>1614</b></span>",
        )
        for value in corrected_values:
            self.assertIn(value, annual_report)
        self.assertNotIn('<div class="ct-val">22,002</div>', annual_report)
        self.assertNotIn('<div class="sw-time">36<small>秒</small></div>', annual_report)
        self.assertNotIn('<div class="sw-time">68<small>分钟</small></div>', annual_report)

    def test_readme_separates_dashboard_and_annual_report_updates(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("普通“更新数据”只更新", readme)
        self.assertIn("不得运行年度报告脚本", readme)
        self.assertIn("只有主人明确强调要更新年度报告时", readme)
        self.assertIn(".\\scripts\\update-and-push.ps1 -Push", readme)
        self.assertIn(".\\scripts\\update-annual-report.ps1 -Push", readme)
        self.assertTrue((ROOT / "scripts" / "update-annual-report.ps1").is_file())

    def test_private_material_is_ignored_but_public_site_files_are_not(self):
        private_paths = (
            ".env",
            ".env.production",
            ".tmp/session.json",
            "bundle.json",
            "dashboard-bundle-2026.json",
            "raw-report.json",
            "chat-export.json",
            "candidate_results.json",
            "confirmed_rules.json",
            "export_audit.json",
            "数据核对清单.md",
            "奖项候选核对清单.md",
            "群年度报告.html",
            "群年度报告_长图.png",
            "cards/01_封面.png",
            "scripts/.vendor/playwright.py",
            "accounts/me.json",
            "profiles/Default/Cookies",
            ".wechat/session.db",
            "wechat-export/messages.json",
            "cookies.txt",
            "logs/update.log",
            "cache.sqlite",
            "secrets/token.txt",
            "private.key",
            "data-export.csv",
            "archive.zip",
        )
        for path in private_paths:
            completed = subprocess.run(
                [
                    "git",
                    "-C",
                    str(ROOT),
                    "check-ignore",
                    "-q",
                    "--no-index",
                    "--",
                    path,
                ],
                check=False,
            )
            self.assertEqual(
                completed.returncode,
                0,
                f"隐私路径没有被 .gitignore 忽略: {path}",
            )

        public_paths = (
            "index.html",
            "data/dashboard-data.json",
            "annual-report/index.html",
            "site.config.json",
            "scripts/update_data.py",
            "src/dashboard.template.html",
        )
        for path in public_paths:
            completed = subprocess.run(
                [
                    "git",
                    "-C",
                    str(ROOT),
                    "check-ignore",
                    "-q",
                    "--no-index",
                    "--",
                    path,
                ],
                check=False,
            )
            self.assertNotEqual(
                completed.returncode,
                0,
                f"公开站点文件被 .gitignore 误伤: {path}",
            )


if __name__ == "__main__":
    unittest.main()
