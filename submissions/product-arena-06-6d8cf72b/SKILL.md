---
name: source-ordered-reading-notes
description: 按论文自身论证结构制作带段落定位的笔记，支持结果检索与跨文献条件比较。
---

# 文献总结与结构化笔记

## 读取案例

先读 `/input/case.json` 与实际任务说明 `task.md`，确认目标、材料、文种及 `output_contract`。读取环境清单列出的本地资源，区分原文、派生文件和任务说明。材料与领域标签不一致时，以原文为准。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/source.py" find /input --limit 12
```

上述命令列出文本候选与真实位置。可加搜索词按需查找，例如 `find /input "accuracy" --limit 8`。JSON 位置使用 JSON Pointer，普通文本按行，XML 优先用原 ID。PDF 使用原页定位。依赖为 Python 3.9+ 标准库；正文中提到的其他程序按已安装条件选用。

## 把结果表与正文论断对齐

当材料有 JATS 正文时，运行 `python3 "$S/scripts/exhibits.py" article.xml`，按图表 ID 找到题注、表头/单元、表下注释以及正文引用该图表的段落。将关键数值连同组别、单位、表注和比较对象写入笔记；跨行跨列按 rowspan/colspan 保留关系。只有图注和正文转述却没有图像或数据时，明确说明可核实的证据范围。

## 执行

1. 先看标题、章节和图表，再读内容。对每篇分别建立章节顺序与作用，例如问题、假设、推导、实证、反例；理论论文无需强套实验模板。为每个关键判断记录“原文提出的问题、作者回答、证据定位、成立条件、尚缺信息”。引言转述的他人成果标成背景；保留负结果和未报告项。

2. 按原论证顺序写一份可独立阅读的短摘要，随后生成可检索笔记，沿用原段 ID。每个定量发现携带指标、单位、组别、比较方向、数据集和不确定度；只保留材料实际给出的字段。多篇材料按 paper ID 分开，同类指标只有在条件一致时才并列比较。相互冲突时保存两条及各自证据。

3. 按关键词用 source.py find 返回候选定位，对核心卡片用 `python3 "$S/scripts/anchor.py" article.xml "原文短引"` 回查。做一次从“方法条件”或“关键局限”反查原段的检索，将需要回读之处记在笔记中。长文可先保存已核对章节，最后核对覆盖。

## 针对本题的复核

材料有 JATS/XML 时运行 `python3 "$S/scripts/sections.py" paper.xml --limit 0 > /app/work/outline.jsonl` 建立全篇证据索引。沿真实章节路径依次做笔记，把定量结论与同节实验条件成对记录，保留理论推导、附录及负结果的原位置。按章节回查摘要未覆盖的关键限制；在证据记录中区分出版商原段 ID 与自建段落序号。


多文档笔记可以直接从最终卡片选出关键证据进行批量回查。每行 JSON 填 file（相对 /input）、locator、quote，再运行 `python3 "$S/scripts/evidence.py" /input /app/work/evidence.jsonl`。相同的 p1 只在指定论文内查询。另从笔记反向抽一条“局限”或“条件”，核查读者能否只凭笔记找到准确原段；摘要只覆盖有证据的结论。

## 最小示例

示例原文 P7 为 “Error fell from 8% to 6% on split B.”，笔记写“在 B 划分上，误差由 8% 降至 6%（P7）”。没有重复次数时记为未报告；不要补写统计显著。

## 交付与复查

依照本案例字段名及类型写 `/app/output/result.json`，保留原 `case_id`、主结果、来源、运行状态、不确定项和所做改动。将任务指定格式的成品放入同一输出目录并验证可打开。需要可编辑 Office、幻灯片或图形时也生成实际 PDF/PNG 预览。已有部分成品可先保存；打不开的材料、原文未报告的事实和还未执行的验证分别记录原因与接手位置。

```sh
python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json
```

该命令显示原输出契约并核对标识及可识别的顶层键。对自然语言说明、嵌套类型、引用关系和实际文件逐项复核。正式案例的比较成绩由平台计算。

## 方法来源

PaperQA 以检索到的证据片段支撑回答。这里用原文段落与笔记卡片的双向索引保留条件和冲突。 [Future-House/paper-qa](https://github.com/Future-House/paper-qa)
