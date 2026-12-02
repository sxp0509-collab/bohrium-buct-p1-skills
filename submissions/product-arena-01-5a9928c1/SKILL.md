---
name: aligned-paper-translation
description: 按原段和版面定位交付双语论文译文，核对术语、数字、限定和残缺原文。
---

# 文献翻译

## 读取案例

先读 `/input/case.json` 与实际任务说明 `task.md`，确认目标、材料、文种及 `output_contract`。读取环境清单列出的本地资源，区分原文、派生文件和任务说明。材料与领域标签不一致时，以原文为准。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/source.py" find /input --limit 12
```

上述命令列出文本候选与真实位置。可加搜索词按需查找，例如 `find /input "accuracy" --limit 8`。JSON 位置使用 JSON Pointer，普通文本按行，XML 优先用原 ID。PDF 使用原页定位。依赖为 Python 3.9+ 标准库；正文中提到的其他程序按已安装条件选用。

## 术语表回查

复核最后一遍时，从已对齐段落直接导出含 id、source、translation 的 JSONL。把经原文确认的术语保存为 JSON 词典，例如 `{"yield":["产率","收率"]}`，再运行 `python3 "$S/scripts/glossary.py" aligned.jsonl terms.json`。仅显示原段出现术语、译段却缺少全部认可译法的段落。结合图注和上下文确认词义，用词典记录合理变体，避免同形异义词被全局替换。

## 执行

1. 先从任务取得目标语言、术语表、翻译范围和输出格式。建立以“文献＋章节＋原段 ID”为键的清单，原有 ID 优先。续页段保留两个定位；标题、列表、图注和脚注按请求分别纳入。无法可靠分栏时看原页。两个文件可能是同篇不同表示，先核对 DOI 和段落。

2. 逐段保留原文与译文。每次翻译时回看上一段的指代对象，写全被动结构的施事或保留原有歧义。首次出现的缩写登记原词、选译及例外语境；同形异义词按上下文分条。术语表要回查图注和结论。译完比较否定范围、因果方向、条件、比较对象、置信区间、数值和单位；表格逐行核对组别与列头。不能从上下文落实的译法给候选及确认依据。

3. 对高风险段将原文和译文分别保存为两个纯文本片段，运行 `python3 "$S/scripts/pair.py" original.txt translation.txt`。核对数量差异和限定词提示，科学记数法、全角符号和重排可能需要人工判断。最后按 ID 检查覆盖、重复与顺序。交付连续可读译文、逐段对照和实际术语决策，按案例字段存放。

## 针对本题的复核

长文开始翻译前先建立按原文顺序排列的段落清单。对分段纯文本运行 `python3 "$S/scripts/segments.py" original.txt > /app/work/segments.jsonl`，空行之间的跨行文本共用原文行范围。逐段产出含 id 和 translation 的 JSONL 后，以同一命令加 `--translation translated.jsonl` 核对缺段、重复、空译和次序。多篇分别运行。需要拆并段时保留原定位并说明映射，再用已有的数量和语义检查核对译文。最终仍按任务要求交付可读译文。


先检查段落覆盖，再核对译法。两份对齐的纯文本（段间空行）可直接运行 `python3 "$S/scripts/paragraphs.py" original.txt translation.txt`。在标题、摘要、正文和图注分别抽查同一术语。若 10 mg 变为 10 g，即使两处数字相同，报告也会列出单位变化。段数不同时先用原段 ID 对齐拆并段，再局部核查；术语的语义例外和等价单位换算写入变更说明。

## 最小示例

示例原段 P3 为 “Only at 20 °C, X may fall by 5%.”。译作“仅在 20 °C 时，X 可能下降 5%。”。按上面的命令核对两个片段，再核实 only 和 may 各自修饰的内容。若改文把 5% 写成 50%，报告会列出两个数值。

## 交付与复查

依照本案例字段名及类型写 `/app/output/result.json`，保留原 `case_id`、主结果、来源、运行状态、不确定项和所做改动。将任务指定格式的成品放入同一输出目录并验证可打开。需要可编辑 Office、幻灯片或图形时也生成实际 PDF/PNG 预览。已有部分成品可先保存；打不开的材料、原文未报告的事实和还未执行的验证分别记录原因与接手位置。

```sh
python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json
```

该命令显示原输出契约并核对标识及可识别的顶层键。对自然语言说明、嵌套类型、引用关系和实际文件逐项复核。正式案例的比较成绩由平台计算。

## 方法来源

PDFMathTranslate 保留公式及版面元素。这里把同样需要保护的内容落实到段落对照和逐项复核，译文可以独立修改。 [Byaidu/PDFMathTranslate](https://github.com/Byaidu/PDFMathTranslate)
