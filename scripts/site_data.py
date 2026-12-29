import datetime
import json


def _format_duration(seconds, compact=False):
    if seconds is None:
        return "—"
    total = max(0, int(round(float(seconds))))
    if total < 60:
        return f"{total}秒"
    if total < 3600:
        minutes, remainder = divmod(total, 60)
        return (
            f"{minutes}分"
            if compact or remainder == 0
            else f"{minutes}分{remainder}秒"
        )
    if total < 86400:
        return f"{total / 3600:.1f}小时"
    return f"{total / 86400:.1f}天"


def _duration_value_unit(seconds):
    if seconds is None:
        return "—", ""
    total = max(0.0, float(seconds))
    if total < 60:
        return f"{round(total):d}", "秒"
    if total < 3600:
        return f"{total / 60:.1f}", "分钟"
    if total < 86400:
        return f"{total / 3600:.1f}", "小时"
    return f"{total / 86400:.1f}", "天"


def _percent(value):
    try:
        return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return "0.0%"


def _event_date(timestamp):
    return datetime.datetime.fromtimestamp(timestamp).strftime("%m-%d")


def build_page_data(bundle, start_label="", end_label=""):
    report = (
        json.loads(bundle["report_json"])
        if isinstance(bundle["report_json"], str)
        else bundle["report_json"]
    )
    summary = report["summary"]
    rankings = report["rankings"]
    events = report["events"]

    host_items_raw = rankings.get("球头榜(发起次数)", [])
    host_items = [
        {"name": item["名字"], "count": item["次数"], "unit": "场"}
        for item in host_items_raw[:10]
    ]
    highlight_host = host_items[0]["name"] if host_items else "—"

    iron_items_raw = rankings.get("铁人榜(最终留存)", [])
    iron_items = [
        {
            "name": item["名字"],
            "count": f"{item['最终留存']}/{item['报名总次数']} 场",
        }
        for item in iron_items_raw[:10]
    ]
    full_attendance = [
        f"{item['名字']}（{item['最终留存']}场全勤）"
        for item in iron_items_raw
        if item["报名总次数"] > 0
        and item["最终留存"] == item["报名总次数"]
    ]

    speed_key = next(
        (key for key in rankings if key.startswith("秒接榜")),
        "",
    )
    speed_data = rankings.get(speed_key, {})
    fast_items = []
    for item in speed_data.get("最快", [])[:5]:
        fast_items.append({
            "name": item["名字"],
            "highlight": (
                f"最快前3均值 {_format_duration(item['最快前3均值(秒)'])}"
                f" · 纪录 {_format_duration(item['最快纪录(秒)'])}"
            ),
            "fastCount": f"{item['闪电次数(≤3分钟)']}次",
            "joinCount": f"{item['响应场次']}场",
            "median": _format_duration(item["总中位(秒)"]),
        })

    slow_raw = speed_data.get("最慢", [])[:5]
    slow_max = max((item["总中位(秒)"] for item in slow_raw), default=1) or 1
    slow_items = [
        {
            "name": item["名字"],
            "sub": f"（参与 {item['响应场次']} 场）",
            "score": f"总中位 {_format_duration(item['总中位(秒)'])}",
            "percent": max(8, round(item["总中位(秒)"] / slow_max * 100)),
        }
        for item in slow_raw
    ]

    pigeon_rank_items = [
        {
            "name": item["名字"],
            "badge": f"{item['鸽子次数']} 次",
            "detail": "案发日期：" + ("、".join(item.get("场次", [])) or "—"),
        }
        for item in rankings.get("鸽子榜(接龙后取消)", [])[:10]
    ]

    pigeon_events = [event for event in events if event.get("鸽子")]
    pigeon_log_items = [
        {
            "date": _event_date(event["first_snap"]),
            "title": event["desc"],
            "names": event["鸽子"],
        }
        for event in pigeon_events
    ]

    records = []
    for event in events:
        median = event.get("响应时间中位数(秒)")
        records.append({
            "date": _event_date(event["first_snap"]),
            "desc": event["desc"] or "（无描述）",
            "host": event["organizer"],
            "ratio": f"{event['最终人数']}/{event['peak']}",
            "pigeon": event["鸽子数"],
            "grouped": bool(event["full"]),
            "median": _format_duration(median, compact=True),
        })
    record_dates = [record["date"] for record in records]
    span_start = start_label or (min(record_dates) if record_dates else "最早")
    span_end = end_label or (max(record_dates) if record_dates else "最新")

    group_name = summary["群"]
    member_count = summary["群成员数"]
    total_events = summary["发起接龙总数"]
    full_size = 10
    for key in summary:
        if key.startswith("成团场次(满"):
            try:
                full_size = int(key.removeprefix("成团场次(满").removesuffix("人)"))
            except ValueError:
                pass
            break

    median_value, median_unit = _duration_value_unit(
        summary.get("响应时间中位数(秒)")
    )
    average_response = summary.get("响应时间平均(秒)")
    full_events = summary.get(f"成团场次(满{full_size}人)", 0)
    full_rate = summary.get("成团占比", 0)

    return {
        "meta": {
            "pageTitle": f"{group_name} · 群接龙数据统计",
            "heroTitle": f"{group_name} · 群接龙统计",
            "heroSubtitle": "自动生成的接龙数据看板 · 球局、榜单与鸽子记录",
            "footerNote": f"🏐 {group_name} · 数据由本地微信记录自动统计",
            "highlightHost": highlight_host,
            "badges": [
                {
                    "label": "📅 统计跨度",
                    "value": f"{span_start} ~ {span_end}",
                },
                {"label": "👥 群成员", "value": f"{member_count} 人"},
                {"label": "🏐 原生接龙", "value": f"{summary['原生接龙']} 场"},
            ],
        },
        "summaryStats": [
            {
                "icon": "📣",
                "label": "发起接龙总数",
                "value": total_events,
                "unit": "场",
                "desc": (
                    f"成团（满{full_size}人）{full_events} 场"
                    f" · {_percent(full_rate)}"
                ),
            },
            {
                "icon": "🙌",
                "label": "最终有效人次",
                "value": summary["最终有效接龙人次"],
                "unit": "人次",
                "desc": (
                    f"累计报名 {summary['累计接龙人次(含取消)']}"
                    f" · 历史总峰值 {summary['历史总峰值人次']}"
                ),
            },
            {
                "icon": "🔥",
                "label": f"平均成团率 (满{full_size}人)",
                "value": _percent(summary.get(f"平均成团率(满{full_size})", 0)),
                "unit": "热度",
                "desc": f"单场平均群响应率 {_percent(summary['平均响应率'])}",
            },
            {
                "icon": "⏱️",
                "label": "中位响应时间",
                "value": median_value,
                "unit": median_unit or "响应",
                "desc": (
                    "剔除发起人 · "
                    f"平均 {_format_duration(average_response)}"
                ),
            },
            {
                "icon": "🕊️",
                "label": "累计鸽子次数",
                "value": summary["鸽子总次数"],
                "unit": "次",
                "desc": (
                    f"涉及 {summary['鸽子涉及场次']} 场接龙"
                    f" · 鸽子率 {_percent(summary['鸽子率'])}"
                ),
            },
        ],
        "hostBoard": {
            "title": "👑 球头榜",
            "tag": "发起接龙 Top 10",
            "items": host_items,
        },
        "ironBoard": {
            "title": "🦾 铁人榜",
            "tag": "最终留存 / 报名总场次 Top 10",
            "noteHtml": (
                "💡 <strong>全勤满贯选手：</strong>"
                + "、".join(full_attendance[:8])
                if full_attendance
                else ""
            ),
            "items": iron_items,
        },
        "fastBoard": {
            "title": "⚡ 闪电秒接榜",
            "tag": "最快前3次均值（≥3场）",
            "items": fast_items,
        },
        "slowBoard": {
            "title": "🦥 佛系慢接榜",
            "tag": "按总中位响应时间",
            "items": slow_items,
        },
        "pigeonRankBoard": {
            "title": "🕊️ 鸽王排行榜",
            "tag": "接龙后取消 Top 10",
            "items": pigeon_rank_items,
        },
        "pigeonLogBoard": {
            "title": "🔎 鸽子案发现场",
            "tag": f"共 {len(pigeon_events)} 场出现退出记录",
            "items": pigeon_log_items,
        },
        "records": records,
    }
