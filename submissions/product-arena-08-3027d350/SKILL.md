---
name: paper-layout-provenance
description: 还原科研 PDF 的段落、表格和版面顺序，保留原页、坐标及异常区域。
---

# 文献文档解析

## 读取案例

先读 `/input/case.json` 与实际任务说明 `task.md`，确认目标、材料、文种及 `output_contract`。读取环境清单列出的本地资源，区分原文、派生文件和任务说明。材料与领域标签不一致时，以原文为准。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/source.py" find /input --limit 12
```

上述命令列出文本候选与真实位置。可加搜索词按需查找，例如 `find /input "accuracy" --limit 8`。JSON 位置使用 JSON Pointer，普通文本按行，XML 优先用原 ID。PDF 使用原页定位。依赖为 Python 3.9+ 标准库；正文中提到的其他程序按已安装条件选用。

## 从 PDF 直接生成可回看的版面记录

可在新工作目录执行 `python3 "$S/scripts/read_pdf.py" paper.pdf --preview /app/work/pages --page 1 > /app/work/blocks.jsonl`。它用 Poppler 解析真实 PDF，并渲染指定页和字层稀疏、空白或含替换字符的页。打开 PNG 判定扫描、真实空页、失真字符或图片表格；页内某块是图像时即使整页字数正常也需指定该页。只对需要的区域使用可用 OCR，核对后写入页号、坐标和识别方式。其 JSONL 可直接用于表格区域还原。

## 执行

1. 从真正的 PDF 开始，先看页数、旋转、加密、目录及代表页。按页识别有字层、扫描或混合区。对有字层页面运行 `pdftotext -bbox-layout paper.pdf /app/work/layout.xhtml`，再用 `python3 "$S/scripts/blocks.py" /app/work/layout.xhtml > /app/work/blocks.jsonl` 输出物理页号、尺寸、原块号、行及词坐标。若无 Poppler，可用已装 PyMuPDF 的 get_text("dict") 读取行、span 和 bbox。页码字段区分 PDF 物理页与印刷页。

2. 内置排序假定单双栏混排，以跨中轴块分带；在有重叠的左右栏先左后右。同页三栏、偏心栏、通栏短标题与浮动图会破坏假定。渲染这些页比较各栏首末行并重排；保留修订前块号。页眉脚仅在位置与内容跨页重复时归入独立区域，脚注保留标记与正文回链。

3. 表格保留行列头、单位、空格、缺失值、跨格和续表页锚，不宜用空字符串掩盖未辨单元。公式保留编号、上下标、希腊字母，必要时截取区域核对。图片页可按可用语言包 OCR 并回看原图；读不清时标原页位置和原因。最终输出章节树、依次排列的段落与结构元素、表格/公式索引及可定位的不确定项；覆盖首尾页与每类异常版式。

## 针对本题的复核

复杂表先渲染目标页确认表体矩形和列边界，再读取已有的 blocks.jsonl。例如 `python3 "$S/scripts/table_region.py" /app/work/blocks.jsonl --page 2 --rect 40 150 540 410 --cuts 230 380`（坐标仅为示例）。同一物理行按词坐标分配到单元，空列保留；跨边界词会附原坐标。按原图确认多行单元、跨列表头、单位和续页，尤其区分空白与原文的零。输出内保留页、行坐标与原块索引。对缺文字层的表改用局部 OCR 并标记未辨区域。


在 blocks.jsonl 上运行 `python3 "$S/scripts/margins.py" /app/work/blocks.jsonl`，按页首/页尾位置和跨页重复查找页眉、页脚与页号，返回每个候选的原词、页和坐标。只在排版核实后分类，保留原块和回链。尤其注意表格续页的重复列头以及带编号的真实脚注。扫描页的空结果要保留页号，OCR 复核前标作未辨。

## 最小示例

示例两栏页左栏有 L1、L2，右栏有 R1、R2。运行上面的两条命令，核对结果按 L1、L2、R1、R2 阅读，各块仍保留原物理页与 bbox。跨栏表格需在分带处分开处理。

## 交付与复查

依照本案例字段名及类型写 `/app/output/result.json`，保留原 `case_id`、主结果、来源、运行状态、不确定项和所做改动。将任务指定格式的成品放入同一输出目录并验证可打开。需要可编辑 Office、幻灯片或图形时也生成实际 PDF/PNG 预览。已有部分成品可先保存；打不开的材料、原文未报告的事实和还未执行的验证分别记录原因与接手位置。

```sh
python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json
```

该命令显示原输出契约并核对标识及可识别的顶层键。对自然语言说明、嵌套类型、引用关系和实际文件逐项复核。正式案例的比较成绩由平台计算。

## 方法来源

Docling 把阅读顺序、表格结构与版面块共同表示。这里保留单词坐标并按页分带排序，歧义版面可回看原页逐块修订。 [docling-project/docling](https://github.com/docling-project/docling)
