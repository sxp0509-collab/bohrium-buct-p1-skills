---
name: queryable-paper-graph
description: 把多篇文献构建为有独立来源、方向和证据的实体关系图，支持实际查询与增量合并。
---

# 文献知识图谱构建

## 读取案例

先读 `/input/case.json` 与实际任务说明 `task.md`，确认目标、材料、文种及 `output_contract`。读取环境清单列出的本地资源，区分原文、派生文件和任务说明。材料与领域标签不一致时，以原文为准。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/source.py" find /input --limit 12
```

上述命令列出文本候选与真实位置。可加搜索词按需查找，例如 `find /input "accuracy" --limit 8`。JSON 位置使用 JSON Pointer，普通文本按行，XML 优先用原 ID。PDF 使用原页定位。依赖为 Python 3.9+ 标准库；正文中提到的其他程序按已安装条件选用。

## 对照不同论文对同一关系的证据

完成有依据的实体对齐后，运行 `python3 "$S/scripts/compare_edges.py" edges.json`，按有向实体对列出来自不同论文的原始边、谓词、证据和条件。逐组判断是可比较结果、实验条件不同还是原文有冲突；保留各自 source_id、段号和短引。相反方向保留为另一组，关系名不同也不能自动当作矛盾。把最能说明跨篇对齐价值的一组用于实际查询。

## 执行

1. 从 corpus manifest 逐篇读 source ID、DOI、作者、许可与版本，同篇 JSON、XML 和 Markdown 视为不同表示。定位使用原 source_id 与 paragraph_id；JATS 段号不可转换成 PDF 页码。原文有上下标或公式时查出版商 XML。保留每个节点的规范名、类别、原称、证据、稳定 ID；跨篇合并需要相同标识或作者明确给出的同义依据，歧义缩写保留分立节点。

2. 每条有向边登记 from、relation、to、source_id、paragraph_id、quote、适用条件、证据角色。结论比较要对齐指标、基线与条件，共现不能自动产生“使用”或“优于”。用 anchor.py 回查具体文件和短引；冲突保留来源各自的边。增量导入先复用历史 ID，再记录新建、合并、撤回和未决项。

3. 使用案例规定格式交付图谱；可从实际边列表导出 JSON 数组供 `python3 "$S/scripts/graph.py" edges.json --node N1` 查询。还可按 --relation、--source 或组合筛选。至少运行三个与语料相关的问题，例如某方法由哪些论文使用、哪些结论共享比较对象、某方法有何带条件的反向证据。报告查询条件、实际子图、原文和空结果边界。最后检查节点 ID 唯一、端点存在、每条边均能回到正确论文。

## 针对本题的复核

当查询需要跨实体连走两步时，运行 `python3 "$S/scripts/paths.py" edges.json METHOD DATASET`（替换为实际节点 ID）。输出直达或两跳路径，每跳保留其原始谓词、条件、source_id、paragraph_id 和短引。可加 `--source paper-A` 限定两跳都来自同一论文。两段分别有出处的路径不能直接推出新的因果或性能断言；展示每跳的出处，多篇拼接时标明边界。


两篇论文出现相同缩写时，以各自原文的全称及限定归并。边的 file、locator、quote 可逐行导出到 evidence.jsonl，再用 `python3 "$S/scripts/evidence.py" /input /app/work/evidence.jsonl` 检查证据归属。若任务要求图文件，执行 `python3 "$S/scripts/graphml.py" edges.json > graph.graphml`。同一对端点可输出多条有向边，保留各自的来源、短引、条件和冲突。图中节点由边派生；案例要求的孤立实体要在实体清单中另外保留。

## 最小示例

示例边 [{"from":"M","to":"D","relation":"tested_on","source_id":"A","paragraph_id":"p7","quote":"M was tested on D."}]。以 --node M --source A 查询返回这条带 p7 的边；用 --source B 查询返回 []，其含义为当前证据集中未找到。

## 交付与复查

依照本案例字段名及类型写 `/app/output/result.json`，保留原 `case_id`、主结果、来源、运行状态、不确定项和所做改动。将任务指定格式的成品放入同一输出目录并验证可打开。需要可编辑 Office、幻灯片或图形时也生成实际 PDF/PNG 预览。已有部分成品可先保存；打不开的材料、原文未报告的事实和还未执行的验证分别记录原因与接手位置。

```sh
python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json
```

该命令显示原输出契约并核对标识及可识别的顶层键。对自然语言说明、嵌套类型、引用关系和实际文件逐项复核。正式案例的比较成绩由平台计算。

## 方法来源

GraphRAG 通过文本单元、实体和关系支持查询。这里收紧到逐条证据的邻接查询，让读者从结果边回到原文。 [microsoft/graphrag](https://github.com/microsoft/graphrag)
