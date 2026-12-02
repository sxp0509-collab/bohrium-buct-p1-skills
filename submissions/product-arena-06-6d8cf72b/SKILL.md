---
name: source-ordered-reading-notes
description: 按论文自身论证结构制作带段落定位的笔记，支持结果检索与跨文献条件比较。
---

# 文献总结与结构化笔记

先读 `/input/case.json`、任务说明和实际原材料；保留原 case_id 及 output_contract 的字段和类型。按案例指定的文种、范围和产物优先交付可用部分。

## 从原材料开始

沿论文真实章节顺序写短摘要，再针对问题、方法条件、负结果或限制定位支持段落。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/retrieve.py" "baseline uncertainty" paperA.xml paperB.xml --top 5
```

命令里的文件名和参数是示例，运行时替换为案例中的实际值。用实际原文中的术语检索。候选保留文件、原段或文内序号、匹配词和上下文。核对相邻段与图表，区分背景转述、作者观察及读者推断。没有匹配时改用原文同义词或直接浏览章节。

## 交付和复核

每条核心笔记写明判断、成立条件、论文身份和可回查位置；定量结果带单位、比较对象与不确定度。跨篇争议保留双方记录。

示例复核：同名 p1 出现在两篇论文中时，检索结果须保留两份文件名。词命中只定位候选；不能据此认定论断成立。

将实际产物与 result.json 写入 /app/output，核对每个证据定位、变更记录和缺失原因。最后运行 `python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json`，并打开所需产物检查。其他输入、依赖、已有入口和方法来源见[章节索引、图表回链与跨篇核验](references/workflow.md)。
