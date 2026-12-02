---
name: queryable-paper-graph
description: 把多篇文献构建为有独立来源、方向和证据的实体关系图，支持实际查询与增量合并。
---

# 文献知识图谱构建

先读 `/input/case.json`、任务说明和实际原材料；保留原 case_id 及 output_contract 的字段和类型。按案例指定的文种、范围和产物优先交付可用部分。

## 从原材料开始

从各篇原文提取节点、关系和条件，为每个独立实体保留稳定 ID，再审计端点、来源和别名。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/integrity.py" nodes.json edges.json > /app/work/integrity.json
```

命令里的文件名和参数是示例，运行时替换为案例中的实际值。节点列表使用 id、name、aliases，边列表使用 from、to、relation、source_id、paragraph_id、quote。可从契约中的已有列表导出。优先修复悬空端点和缺失证据，再核实规范化后相撞的别名。

## 交付和复核

交付实际图文件、至少三个带真实子图与出处的查询、增量合并记录和保留的冲突。孤立节点若有来源且属于题目范围，应保留。

示例复核：两个不同实体都用缩写 IR 时，仅列出候选冲突。强行合并会改变路径查询结果；需要能指向原文定义的证据才能归并。

将实际产物与 result.json 写入 /app/output，核对每个证据定位、变更记录和缺失原因。最后运行 `python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json`，并打开所需产物检查。其他输入、依赖、已有入口和方法来源见[跨论文比较、路径查询及 GraphML 导出](references/workflow.md)。
