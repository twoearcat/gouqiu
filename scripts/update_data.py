import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from build_site import build_site
from site_data import build_page_data


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXTRACTOR = (
    ROOT.parent / "微信小玩具合集" / "NewJielong.py"
)
DATA_PATH = ROOT / "data" / "dashboard-data.json"
CONFIG_PATH = ROOT / "site.config.json"


def _run_extractor(args):
    extractor = Path(args.extractor).resolve()
    if not extractor.is_file():
        raise FileNotFoundError(f"找不到狗求杯数据提取脚本: {extractor}")

    command = [
        sys.executable,
        str(extractor),
        "--dashboard-bundle",
        "--json",
    ]
    if args.start:
        command.extend(["--start", args.start])
    if args.end:
        command.extend(["--end", args.end])
    if args.full_size is not None:
        command.extend(["--full-size", str(args.full_size)])
    if args.cli_path:
        command.extend(["--cli-path", args.cli_path])

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=300,
        check=False,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "").strip()
        raise RuntimeError(detail[-1600:] or "狗求杯数据提取失败")

    stdout = completed.stdout.strip()
    start = stdout.find("{")
    end = stdout.rfind("}")
    if start < 0 or end < start:
        raise RuntimeError("提取脚本没有返回有效的 JSON 数据")
    return json.loads(stdout[start:end + 1])


def _load_bundle(args):
    if args.bundle:
        return json.loads(
            Path(args.bundle).resolve().read_text(encoding="utf-8")
        )
    return _run_extractor(args)


def main():
    parser = argparse.ArgumentParser(
        description="只更新狗球求求球杯接龙统计并重建公开首页"
    )
    parser.add_argument(
        "--bundle",
        help="已有 dashboard bundle JSON；不提供时会从本地微信记录重新提取",
    )
    parser.add_argument(
        "--extractor",
        default=str(DEFAULT_EXTRACTOR),
        help="NewJielong.py 路径",
    )
    parser.add_argument("--start", default="", help="起始日期 YYYY-MM-DD")
    parser.add_argument("--end", default="", help="结束日期 YYYY-MM-DD")
    parser.add_argument("--full-size", type=int, default=None)
    parser.add_argument("--cli-path", default="", help="wechat-cli 源码目录")
    args = parser.parse_args()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    bundle = _load_bundle(args)
    page_data = build_page_data(bundle, args.start, args.end)

    expected_group = config["groupName"]
    actual_title = page_data.get("meta", {}).get("heroTitle", "")
    if expected_group not in actual_title:
        raise ValueError(
            f"拒绝更新：只允许“{expected_group}”，收到的是“{actual_title or '未知群聊'}”"
        )

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(
        json.dumps(page_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    output_path = build_site()
    print(f"已更新数据: {DATA_PATH}")
    print(f"已重建首页: {output_path}")
    print(f"群聊: {page_data['meta']['heroTitle']}")
    print(f"接龙记录: {len(page_data['records'])} 场")


if __name__ == "__main__":
    main()
