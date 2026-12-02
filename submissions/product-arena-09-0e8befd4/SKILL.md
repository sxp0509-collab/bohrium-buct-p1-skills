---
name: atomic-evidence-publications
description: 把科研表述拆成带最小证据和来源元数据的原子断言，按要求导出可解析记录。
---

# Nanopublication

先读 `/input/case.json`、任务说明和实际原材料；保留原 case_id 及 output_contract 的字段和类型。按案例指定的文种、范围和产物优先交付可用部分。

## 从原材料开始

按任务要求选定可验证的原子断言，并明确所用文献版本。若需 TriG，可在导出同一步核对原段的引文。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/grounded_export.py" /input claims.jsonl /app/work/verified.trig > /app/work/export-review.json
```

命令里的文件名和参数是示例，运行时替换为案例中的实际值。每行使用 file（相对输入根）、source、locator、quote、statement，可带 authors、year、doi、version。逐行查阅未导出原因；同一段的不同来源或过短引文需回原文。仅把确认后的文件写入正式输出。

## 交付和复核

保留断言、最小充分证据、来源身份、出版和制作元数据，按要求交付 RDF 或 JSON。若仅部分可核实，保留草稿与逐条未决原因。

示例复核：A.xml 与 B.xml 各有 p1 时，只有指定文件和段落的引文一致才导出。文字一致仍须人工判断该证据是否支持整个断言。

将实际产物与 result.json 写入 /app/output，核对每个证据定位、变更记录和缺失原因。最后运行 `python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json`，并打开所需产物检查。其他输入、依赖、已有入口和方法来源见[四图结构、元数据归属与回读检查](references/workflow.md)。
