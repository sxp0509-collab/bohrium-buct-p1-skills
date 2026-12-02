---
name: paper-layout-provenance
description: 还原科研 PDF 的段落、表格和版面顺序，保留原页、坐标及异常区域。
---

# 文献文档解析

先读 `/input/case.json`、任务说明和实际原材料；保留原 case_id 及 output_contract 的字段和类型。按案例指定的文种、范围和产物优先交付可用部分。

## 从原材料开始

以真实 PDF 为起点，用 read_pdf.py 检查字层、栏序和页面尺寸。对扫描页或指定异常页，先渲染不含裁切边的整页 PNG，再核对识别坐标。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/ocr_region.py" /app/work/pages/page-2.png --page 2 --size 612 792 --lang eng > /app/work/page2-ocr.json
```

命令里的文件名和参数是示例，运行时替换为案例中的实际值。替换为实际物理页和显示尺寸（点）。使用已安装的 Tesseract 及语言包；已有同张完整 PNG 的 TSV 可加 --tsv 重用。脚本将像素框映射回原页并保留行号和置信度。裁切、旋转或倾斜校正需先还原坐标变换。

## 交付和复核

每段、表格及公式保留原页和区块，标明字层或 OCR。低置信度和关键符号都要对照原图；物理行与逻辑单元格分别标注。

示例复核：一页只有图像表时，保留数值 0、空白和未辨三种状态。即使 OCR 置信度高，单位、负号与上下标仍需放大核对。

将实际产物与 result.json 写入 /app/output，核对每个证据定位、变更记录和缺失原因。最后运行 `python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json`，并打开所需产物检查。其他输入、依赖、已有入口和方法来源见[PDF 字层、栏序、跨页表格与页边文字](references/workflow.md)。
