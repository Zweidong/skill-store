# Skill Store

让 AI 根据当前任务，从 [Skills Store](https://skillstore.fyi) 找到合适的 Agent Skill，并在匹配的候选中优先选用 GitHub 星标较多的仓库。本站没有合适结果时，AI 可以直接搜索 GitHub。

## 安装

在项目目录中使用 [Skills CLI](https://github.com/vercel-labs/skills) 安装，按提示选择客户端。

```sh
npx skills add Zweidong/skill-store --skill skill-store
```

也可以从 [Releases](https://github.com/Zweidong/skill-store/releases/latest) 下载 `skill-store-v1.0.0.zip`，将解压出的 `skill-store` 文件夹放进客户端的技能目录，按客户端提示重新加载。搜索脚本只依赖 Python 3 标准库。

## 第一次使用

在支持 Skill 的 AI 客户端里试试这两句话。

> 用 skill-store 找三个能把周报做成 PPT 的技能，比较它们的适用场景和仓库星标，只给建议。

> 用 skill-store 选择一个适合的 PPT 技能，把我附上的周报做成 5 页演示文稿。最后一页列出下周计划。

是否自动触发取决于客户端。默认由 AI 核对具体技能、来源及依赖，临时读取所需文件并继续原任务。只有明确要求安装时才会长期保留其他技能。

## 命令行搜索

从解压后的技能目录运行。

```sh
python3 scripts/find.py pptx powerpoint 幻灯片 --limit 5
python3 scripts/find.py --github powerpoint
```

默认下载网站公开索引，在本地匹配任一关键词。`--github` 会将关键词发送给 GitHub，请只用公开关键词。用 `--site` 可指定兼容的索引站点。

结果按仓库星标排序。星标属于整个仓库，站内数据来自定期快照。空的 `matches` 表示只匹配到仓库信息。脚本仅列出候选，具体技能的选择、检查和使用由 AI 完成。
