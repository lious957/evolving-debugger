# evolving-debugger

问题排查知识库插件 —— 自我进化，越用越准。

## 功能

- **严格排查方法论**：先查日志 → 提假设 → 验证 → 再改代码，禁止猜测
- **知识库积累**：每次排查自动归档为结构化案例（JSONL 格式）
- **历史案例匹配**：新问题时自动搜索知识库，找到相似案例加速定位
- **自我进化**：积累 10 条案例后触发分析，提炼高频模式，反哺排查策略

## 安装

```bash
# 1. 克隆到插件目录
git clone https://github.com/YOUR_USERNAME/evolving-debugger.git \
  ~/.claude/plugins/marketplaces/evolving-debugger

# 2. 在 ~/.claude/settings.json 中注册
```

```json
{
  "extraKnownMarketplaces": {
    "evolving-debugger": {
      "source": { "source": "github", "repo": "YOUR_USERNAME/evolving-debugger" }
    }
  },
  "enabledPlugins": {
    "evolving-debugger@evolving-debugger": true
  }
}
```

## 使用

触发方式 —— 对 Claude 说：

- "帮我排查这个错误"
- "线上 502 了，看看日志"
- "这个 bug 怎么查"

插件自动激活，按方法论引导排查。完成后自动归档案例。

手动查看知识库状态：

```bash
python3 ~/.claude/plugins/marketplaces/evolving-debugger/skills/evolving-debugger/scripts/evolve_check.py
```

手动搜索案例：

```bash
python3 ~/.claude/plugins/marketplaces/evolving-debugger/skills/evolving-debugger/scripts/search_cases.py "502 nginx timeout"
```

## 目录结构

```
evolving-debugger/
├── .claude-plugin/
│   ├── plugin.json          # 插件元数据
│   └── marketplace.json     # 市场清单
├── skills/
│   └── evolving-debugger/
│       ├── SKILL.md         # 核心指令
│       ├── knowledge/
│       │   └── cases.jsonl  # 案例知识库（自动增长）
│       └── scripts/
│           ├── search_cases.py   # 案例搜索
│           └── evolve_check.py   # 进化状态检查
└── README.md
```

## 案例格式（cases.jsonl）

每行一条 JSON：

```json
{
  "id": "1704067200-a3f2",
  "date": "2026-07-08",
  "tags": ["502", "nginx", "uwsgi"],
  "symptom": "用户访问接口返回 502",
  "error_msg": "upstream prematurely closed connection",
  "root_cause": "uwsgi worker 内存超限被 OOM kill",
  "solution": "增加 worker 内存限制，调整 reload-on-rss",
  "evidence": "dmesg 显示 oom-kill，uwsgi 日志显示 worker respawn",
  "lesson": "502 + respawn 组合出现时，优先查 OOM"
}
```

## License

MIT
