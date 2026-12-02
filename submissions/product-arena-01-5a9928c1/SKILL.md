---
name: aligned-paper-translation
description: 按原段和版面定位交付双语论文译文，核对术语、数字、限定和残缺原文。
---

# 科研文献翻译

先读 `/input/case.json`、任务说明和实际原材料；保留原 case_id 及 output_contract 的字段和类型。按案例指定的文种、范围和产物优先交付可用部分。

## 从原材料开始

对含密集公式与引用的长文，将同篇原文按段提取成 UTF-8 文本并保留原段 ID。先分清作者原话、引用和读不清的区域，再翻译。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/protect.py" protect original.txt /app/work/literals.json > /app/work/protected.txt
```

命令里的文件名和参数是示例，运行时替换为案例中的实际值。仅翻译 protected.txt 的自然语言，把保留标识连同原句上下文移动。随后运行 `python3 "$S/scripts/protect.py" restore translated.txt /app/work/literals.json > /app/work/restored.txt`。检查恢复后的公式与引文所在分句、量词及否定范围。

## 交付和复核

每个要求翻译的段落对应原文定位、译文和实际采用的术语；遗漏、重复、歧义及无法识别的片段分开记录。

示例复核：原句包含 `$k=2$` 与 `[3]` 时，恢复后两者应逐字保留。重复或漏掉保留标识会报告差异，此时保留译稿并只修对应位置。

将实际产物与 result.json 写入 /app/output，核对每个证据定位、变更记录和缺失原因。最后运行 `python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json`，并打开所需产物检查。其他输入、依赖、已有入口和方法来源见[词表、段落对齐与数值单位](references/workflow.md)。
