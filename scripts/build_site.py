import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "src" / "dashboard.template.html"
DATA_PATH = ROOT / "data" / "dashboard-data.json"
CONFIG_PATH = ROOT / "site.config.json"
OUTPUT_PATH = ROOT / "index.html"


ANNUAL_REPORT_CSS = r"""
    .annual-report-entry {
      position: fixed;
      right: clamp(14px, 2vw, 28px);
      bottom: max(18px, env(safe-area-inset-bottom));
      z-index: 1400;
      display: grid;
      grid-template-columns: auto minmax(0, 1fr) auto;
      gap: 12px;
      align-items: center;
      width: min(292px, calc(100vw - 28px));
      height: 85px;
      padding: 13px 15px 13px 13px;
      border: 1px solid rgba(255, 236, 190, 0.72);
      border-radius: 22px;
      background:
        radial-gradient(circle at 10% 0%, rgba(255, 210, 120, 0.34), transparent 42%),
        linear-gradient(145deg, #493323, #704b2f 62%, #9d6635);
      color: #fff8e8;
      text-align: left;
      box-shadow: 0 16px 38px rgba(74, 53, 37, 0.28);
      cursor: pointer;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .annual-report-entry:hover {
      transform: translateY(-3px);
      box-shadow: 0 20px 44px rgba(74, 53, 37, 0.34);
    }

    .annual-report-entry:focus-visible,
    .annual-report-close:focus-visible {
      outline: 3px solid #f5b041;
      outline-offset: 3px;
    }

    .annual-report-entry-year {
      display: grid;
      place-items: center;
      width: 52px;
      height: 52px;
      border: 1px solid rgba(255, 239, 198, 0.46);
      border-radius: 17px;
      background: rgba(255, 248, 226, 0.12);
      color: #ffe4a6;
      font-size: 0.92rem;
      font-weight: 900;
      letter-spacing: 0.08em;
    }

    .annual-report-entry-copy {
      display: grid;
      min-width: 0;
      gap: 3px;
    }

    .annual-report-entry-kicker {
      color: #f8d58d;
      font-size: 0.67rem;
      font-weight: 800;
      letter-spacing: 0.12em;
    }

    .annual-report-entry-title {
      overflow: hidden;
      font-size: 0.98rem;
      font-weight: 900;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .annual-report-entry-arrow {
      display: grid;
      place-items: center;
      width: 30px;
      height: 30px;
      border-radius: 50%;
      background: #ffe4a6;
      color: #5a3a24;
      font-weight: 900;
    }

    .annual-report-dialog {
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      max-width: none;
      max-height: none;
      margin: 0;
      padding: 0;
      overflow: hidden;
      border: 0;
      background: #17100b;
    }

    .annual-report-dialog::backdrop {
      background: rgba(23, 16, 11, 0.82);
    }

    .annual-report-shell {
      display: grid;
      grid-template-rows: auto minmax(0, 1fr);
      width: 100%;
      height: 100%;
    }

    .annual-report-toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      min-height: 56px;
      padding: 9px max(18px, env(safe-area-inset-right)) 9px max(18px, env(safe-area-inset-left));
      border-bottom: 1px solid rgba(139, 91, 42, 0.22);
      background: linear-gradient(90deg, #fff8e1, #f7e1a8);
      color: #4a3525;
    }

    .annual-report-toolbar strong {
      overflow: hidden;
      font-size: 0.96rem;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .annual-report-close {
      flex: 0 0 auto;
      border: 1px solid #dfbd72;
      border-radius: 999px;
      padding: 8px 15px;
      background: #fffaf0;
      color: #5b3e27;
      font: inherit;
      font-size: 0.82rem;
      font-weight: 800;
      cursor: pointer;
    }

    .annual-report-frame {
      display: block;
      width: 100%;
      height: 100%;
      border: 0;
      background: #fffdf6;
    }

    body.annual-report-open {
      overflow: hidden;
    }

    @media (max-width: 640px) {
      .annual-report-entry {
        right: 12px;
        bottom: max(12px, env(safe-area-inset-bottom));
        width: min(260px, calc(100vw - 24px));
        height: 66px;
        gap: 9px;
        padding: 10px 12px 10px 10px;
        border-radius: 18px;
      }

      .annual-report-entry-year {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        font-size: 0.8rem;
      }

      .annual-report-toolbar {
        min-height: 52px;
        padding-left: 12px;
        padding-right: 12px;
      }
    }

    @media print {
      .annual-report-entry,
      .annual-report-dialog {
        display: none !important;
      }
    }
"""


def _annual_report_html(config):
    title = html.escape(config["annualReportTitle"])
    report_path = html.escape(config["annualReportPath"], quote=True)
    return f"""
  <button type="button" class="annual-report-entry" id="openAnnualReportBtn" aria-haspopup="dialog">
    <span class="annual-report-entry-year">2026</span>
    <span class="annual-report-entry-copy">
      <span class="annual-report-entry-kicker">年度特别收录</span>
      <strong class="annual-report-entry-title">{title}</strong>
    </span>
    <span class="annual-report-entry-arrow" aria-hidden="true">↗</span>
  </button>

  <dialog class="annual-report-dialog" id="annualReportDialog" aria-labelledby="annualReportDialogTitle">
    <div class="annual-report-shell">
      <header class="annual-report-toolbar">
        <strong id="annualReportDialogTitle">{title}</strong>
        <button type="button" class="annual-report-close" id="closeAnnualReportBtn">返回接龙统计</button>
      </header>
      <iframe
        class="annual-report-frame"
        id="annualReportFrame"
        data-src="{report_path}"
        title="{title}"
        allow="fullscreen"
      ></iframe>
    </div>
  </dialog>
"""


ANNUAL_REPORT_JS = r"""
  <script>
    (function () {
      const openButton = document.getElementById("openAnnualReportBtn");
      const dialog = document.getElementById("annualReportDialog");
      const closeButton = document.getElementById("closeAnnualReportBtn");
      const frame = document.getElementById("annualReportFrame");

      function openReport() {
        if (!frame.dataset.loaded) {
          frame.src = frame.dataset.src;
          frame.dataset.loaded = "true";
        }
        if (!dialog.open) dialog.showModal();
        document.body.classList.add("annual-report-open");
      }

      function closeReport() {
        if (dialog.open) dialog.close();
        document.body.classList.remove("annual-report-open");
        openButton.focus({ preventScroll: true });
      }

      openButton.onclick = openReport;
      closeButton.onclick = closeReport;
      dialog.addEventListener("cancel", event => {
        event.preventDefault();
        closeReport();
      });
      dialog.addEventListener("close", () => {
        document.body.classList.remove("annual-report-open");
      });
    })();
  </script>
"""


def _safe_script_json(value):
    return (
        json.dumps(value, ensure_ascii=False, indent=2)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _remove_private_controls(markup):
    markup, count = re.subn(
        r'\s*<div class="dashboard-action-bar" id="dashboardActionBar">.*?</div>\s*</div>',
        "\n",
        markup,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("没有找到需要移除的顶部数据看板操作栏")

    markup, count = re.subn(
        r'\s*<div class="online-wait-overlay online-only" id="onlineWaitOverlay" hidden>.*?</div>\s*</div>',
        "\n",
        markup,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("没有找到需要移除的在线选群遮罩")

    tail_start = markup.find(
        '      const actionStatus = document.getElementById("dashboardActionStatus");'
    )
    render_call = "      renderPage(activeData);"
    tail_end = markup.find(render_call, tail_start)
    if tail_start < 0 or tail_end < 0:
        raise RuntimeError("没有找到看板管理脚本边界")
    markup = markup[:tail_start] + render_call + markup[tail_end + len(render_call):]
    return markup


def render_site(template, page_data, config):
    expected_group = config["groupName"]
    actual_title = page_data.get("meta", {}).get("heroTitle", "")
    if expected_group not in actual_title:
        raise ValueError(
            f"只允许发布“{expected_group}”的数据，收到的是“{actual_title or '未知群聊'}”"
        )

    markup, count = re.subn(
        r'(<script id="pageDataScript">\s*window\.PAGE_DATA = __PAGE_DATA__;\s*)/\*.*?\*/(\s*</script>)',
        r"\1\2",
        template,
        count=1,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError("没有找到模板中的示例数据区")

    markup = _remove_private_controls(markup)
    replacements = {
        "__PAGE_DATA__": _safe_script_json(page_data),
        "__DASHBOARD_RUNTIME__": _safe_script_json({
            "online": False,
            "token": "",
            "baseUrl": "",
        }),
        "__DASHBOARD_PAYLOADS__": _safe_script_json({
            "reportText": "",
            "jsonText": "",
        }),
    }
    for placeholder, value in replacements.items():
        if placeholder not in markup:
            raise RuntimeError(f"模板缺少占位符: {placeholder}")
        markup = markup.replace(placeholder, value, 1)

    markup = markup.replace("  </style>", ANNUAL_REPORT_CSS + "\n  </style>", 1)
    markup = markup.replace("<body>", "<body>\n" + _annual_report_html(config), 1)
    markup = markup.replace("</body>", ANNUAL_REPORT_JS + "\n</body>", 1)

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
    leaked = [token for token in forbidden if token in markup]
    if leaked:
        raise RuntimeError("公开页面仍包含管理入口: " + "、".join(leaked))
    return markup


def build_site():
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    page_data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    output = render_site(template, page_data, config)
    OUTPUT_PATH.write_text(output, encoding="utf-8")
    return OUTPUT_PATH


if __name__ == "__main__":
    print(build_site())
