# 💡 Ideas — 每日灵感沉淀库

一个用来沉淀「做想法、做项目时产生的有意思的 idea」的仓库。三个目标：

- 📈 **提升开发效率** — 把重复、繁琐的事交给工具/模型
- 🧭 **扩展开发范围** — 记录那些"做得到但还没做"的方向
- 🧪 **探索大模型边界** — 每条 idea 都标注它在试探 LLM 的哪种能力

---

## 目录结构

```
.
├── README.md                 # 你在看的这个
├── ideas/
│   ├── README.md             # 索引 + 全部 idea 目录表
│   ├── YYYY-MM-DD.md         # 每日灵感日志（早/晚两场追加）
│   └── themes/               # 按主题沉淀的合集
│       └── vr-llm.md         # VR × 大模型 合集（当前主线）
├── templates/
│   └── idea.md               # 单条 idea 的模板
├── scripts/
│   └── generate_ideas.py     # 定时任务调用的生成脚本（无第三方依赖）
└── .github/workflows/
    └── daily-ideas.yml       # 持久化定时任务（GitHub Actions）
```

---

## ⏰ 定时任务（每天 09:00 / 21:00）

每天早晚两场，各自动产出 2~3 条新 idea，追加到当天的 `ideas/YYYY-MM-DD.md`，然后提交。两套机制并存：

| 机制 | 何时跑 | 是否持久 | 需要你做什么 |
|------|--------|----------|--------------|
| **会话内 Cron** | 仅当前 Claude 会话存活且空闲时 | ❌ 会话结束即失效，最多 7 天 | 无 |
| **GitHub Actions**（推荐） | GitHub 服务器上，与本地会话无关 | ✅ 持久 | 加一个 `ANTHROPIC_API_KEY` 仓库 secret |

> ⚠️ 这个远程开发环境是临时容器，闲置后会被回收。所以**真正每天稳定跑**的是 GitHub Actions 那条；会话内 Cron 只在你保持会话开着时有效。

### 启用 GitHub Actions 定时任务（3 步）

1. **加 secret**：仓库 → Settings → Secrets and variables → Actions → New repository secret，名字 `ANTHROPIC_API_KEY`，值是你的 Anthropic API key。
2. **合并到默认分支**：GitHub 的 `schedule` 触发器**只在默认分支（main）上生效**。把本分支合并/推到默认分支后才会按时跑。
3. **校时区**：GitHub Actions 的 cron 用 **UTC**。当前按**中国标准时间 UTC+8** 配好了（09:00→`0 1`、21:00→`0 13`）。在别的时区请改 `.github/workflows/daily-ideas.yml` 里的 cron。

随时可在仓库 Actions 页手动点 **Run workflow** 立刻跑一次试试。

---

## ✍️ 手动加一条 idea

1. 复制 `templates/idea.md` 的格式
2. 追加到当天的 `ideas/YYYY-MM-DD.md`
3. 顺手在 `ideas/README.md` 的目录表里登记一行

---

## 🏷️ 约定

- **类别**：`体验`（VR 内的功能）/ `工具`（提效）/ `前沿`（探边界）
- **难度**：★☆☆☆☆（半天）→ ★★★★★（多周）
- **标签**：`#vr #llm #多模态 #agent #codegen #rag …`
- 每条都尽量写出 **MVP**（最小可验证版本），降低"从想法到动手"的门槛。
