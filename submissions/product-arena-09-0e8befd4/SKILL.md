---
name: atomic-evidence-publications
description: 把科研表述拆成带最小证据和来源元数据的原子断言，按要求导出可解析记录。
---

# Nanopublication

## 读取案例

先读 `/input/case.json` 与实际任务说明 `task.md`，确认目标、材料、文种及 `output_contract`。读取环境清单列出的本地资源，区分原文、派生文件和任务说明。材料与领域标签不一致时，以原文为准。

```sh
S=/skills/weekly-skill
mkdir -p /app/work /app/output
python3 "$S/scripts/source.py" find /input --limit 12
```

上述命令列出文本候选与真实位置。可加搜索词按需查找，例如 `find /input "accuracy" --limit 8`。JSON 位置使用 JSON Pointer，普通文本按行，XML 优先用原 ID。PDF 使用原页定位。依赖为 Python 3.9+ 标准库；正文中提到的其他程序按已安装条件选用。

## 在最终文件上核对命名图

导出 TriG 后，如环境有 RDFLib，可运行 `python3 "$S/scripts/verify_trig.py" claims.trig`。报告逐个 Head 检查断言、溯源、发布信息的图是否独立且非空，断言是否有证据关系，以及发布信息是否属于该知识单元。通过后仍须检查原文是否支持完整限定条件。如需导出其他标准编码或使用不同溯源谓词，按任务约定额外验证。

## 执行

1. 先确认材料清单、论文身份和版本，再抽取结论。把含“而且”的两项结果拆开，但否定、比较对象、干预、条件和效应方向要留在对应断言。区分作者实测、引用他人和读者推断。每条断言选择足以支持它的最短原文，必要时补附上下文；同一数值涉及两个分组时把对应表头或行一起定位。

2. 从当前论文的元数据读取作者、年份、标识和版本。论文作者与本次记录的制作方分别保存。用 `python3 "$S/scripts/anchor.py" source.xml "原文短引"` 验证来源，匹配多处时再给 --locator。复查引文是否支持谓词与限定，并显式记录缺失元数据。

3. 优先遵循案例序列化格式。如需 TriG，每行 JSON 填字符串 source、locator、quote、statement，运行 `python3 "$S/scripts/nanopub.py" claims.jsonl > claims.trig`。输出 Head、Assertion、Provenance、PublicationInfo 四图；如需结构化主谓宾、有类型值、作者或版本，按真实元数据扩充相应图。相同内容有稳定 URN；更换证据会得到新记录，记录版本关系。可用安装的 RDFLib Dataset.parse(format="trig") 核对每个 Head 引用的三个图有内容。JSON 交付则做序列化回读并检查断言到定位的链。

## 针对本题的复核

TriG 导出接受可选 authors（姓名数组）、year、doi、version，均写到对应论文的来源节点。给出源论文作者不等于知道知识单元制作者。支持逐文档批量查证：每行给 file（相对 /input）、locator、quote，运行 `python3 "$S/scripts/evidence.py" /input /app/work/evidence.jsonl`。核对单一断言、否定范围和证据角色，再导出。相同段号在不同论文中独立核验。

## 最小示例

示例输入行 {"source":"demo","locator":"p2","quote":"At 4 K, X fell.","statement":"在 4 K 下，X 下降。"}。执行导出命令会得到一组四个命名图，证据节点同时记录 p2 和短引，文献作者未知时保留缺失状态。

## 交付与复查

依照本案例字段名及类型写 `/app/output/result.json`，保留原 `case_id`、主结果、来源、运行状态、不确定项和所做改动。将任务指定格式的成品放入同一输出目录并验证可打开。需要可编辑 Office、幻灯片或图形时也生成实际 PDF/PNG 预览。已有部分成品可先保存；打不开的材料、原文未报告的事实和还未执行的验证分别记录原因与接手位置。

```sh
python3 "$S/scripts/source.py" verify /input/case.json /app/output/result.json
```

该命令显示原输出契约并核对标识及可识别的顶层键。对自然语言说明、嵌套类型、引用关系和实际文件逐项复核。正式案例的比较成绩由平台计算。

## 方法来源

RDFLib 支持命名图和 TriG，可独立解析结构。这里按断言、来源和发布信息分图，保留精确引文与定位。 [RDFLib/rdflib](https://github.com/RDFLib/rdflib)
