#!/usr/bin/env python3
"""每日 idea 生成器。

调用 Anthropic Messages API 产出 2~3 条新 idea，追加到当天的
`ideas/YYYY-MM-DD.md`。无第三方依赖（仅用标准库）。

由 `.github/workflows/daily-ideas.yml` 定时触发；也可本地手动跑：

    ANTHROPIC_API_KEY=sk-... python scripts/generate_ideas.py

可用环境变量：
    ANTHROPIC_API_KEY   必填，Anthropic API key
    IDEAS_MODEL         模型，默认 claude-sonnet-4-6
    IDEAS_FOCUS         聚焦主题，默认 VR × 大模型
    IDEAS_COUNT         生成条数，默认 2
    IDEAS_SESSION       "早" / "晚"，用于小标题，默认按本地小时推断
    IDEAS_DATE          目标日期 YYYY-MM-DD，默认今天
"""
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDEAS_DIR = ROOT / "ideas"
API_URL = "https://api.anthropic.com/v1/messages"

MODEL = os.environ.get("IDEAS_MODEL", "claude-sonnet-4-6")
FOCUS = os.environ.get("IDEAS_FOCUS") or "虚拟现实（VR/AR/XR）与大模型的结合"
COUNT = int(os.environ.get("IDEAS_COUNT", "2"))


def existing_titles(limit: int = 80) -> list[str]:
    """扫描已有 idea 标题（### 开头），用于去重提示。"""
    titles: list[str] = []
    for f in sorted(IDEAS_DIR.rglob("*.md")):
        try:
            text = f.read_text(encoding="utf-8")
        except OSError:
            continue
        for m in re.finditer(r"^#{3,4}\s+\d*\.?\s*(.+)$", text, re.M):
            titles.append(m.group(1).strip())
    # 去重保序，取最近的 limit 条
    seen, out = set(), []
    for t in reversed(titles):
        if t not in seen:
            seen.add(t)
            out.append(t)
    return list(reversed(out))[-limit:]


def build_prompt(avoid: list[str]) -> str:
    avoid_block = "\n".join(f"- {t}" for t in avoid) or "（暂无）"
    return f"""你是一个帮我沉淀开发灵感的助手。请生成 {COUNT} 条**全新**的、有意思且可落地的 idea。

主线聚焦：{FOCUS}。也允许少量发散到「提效工具」或「探索大模型边界的前沿实验」。

硬性要求：
1. 不要与下面已有的 idea 重复或仅换皮：
{avoid_block}
2. 每条都要能在 1~3 天做出最小可验证版本（MVP）。
3. 用中文，严格按下面的 Markdown 模板，不要任何额外开场白或结语，直接从 `### 1.` 开始：

### 1. <一句话标题>
- **类别**: 体验 / 工具 / 前沿
- **概念**: 一两句讲清楚。
- **为什么有意思**: 解决了什么 / 好玩在哪。
- **探索的大模型边界**: 试探 LLM 的哪种能力。
- **建议技术栈**: 引擎 / SDK / 模型能力。
- **MVP**: 1~3 天能跑通的最小闭环。
- **难度**: ★★☆☆☆
- **标签**: #vr #llm
"""


def call_api(prompt: str) -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("ERROR: 环境变量 ANTHROPIC_API_KEY 未设置。")
    body = json.dumps(
        {
            "model": MODEL,
            "max_tokens": 2000,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ERROR: API 返回 {e.code}: {e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"ERROR: 请求失败: {e.reason}")
    return "".join(
        block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
    ).strip()


def main() -> None:
    today = os.environ.get("IDEAS_DATE") or datetime.date.today().isoformat()
    session = os.environ.get("IDEAS_SESSION") or (
        "早" if datetime.datetime.now().hour < 14 else "晚"
    )

    ideas_md = call_api(build_prompt(existing_titles()))
    if not ideas_md:
        sys.exit("ERROR: 模型未返回内容。")

    IDEAS_DIR.mkdir(parents=True, exist_ok=True)
    day_file = IDEAS_DIR / f"{today}.md"
    header = "" if day_file.exists() else f"# {today}\n\n> 每日灵感日志。早/晚两场追加。\n"
    section = f"\n## {'☀️ 早场' if session == '早' else '🌙 晚场'}（自动生成）\n\n{ideas_md}\n"

    with day_file.open("a", encoding="utf-8") as fh:
        fh.write(header + section)

    print(f"已追加 {COUNT} 条 idea 到 {day_file.relative_to(ROOT)}（{session}场）")


if __name__ == "__main__":
    main()
