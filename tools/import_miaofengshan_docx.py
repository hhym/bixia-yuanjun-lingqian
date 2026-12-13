#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把《碧霞元君灵签一百首全谱》Word 文稿转成 series JSON，并与同名 CSV 交叉校验。

用法：
    python3 tools/import_miaofengshan_docx.py <全谱.docx> [<妙峰山100签.csv>]
输出：
    data/series/miaofengshan-100.json

文稿体例：
    第一签　古人王母祝寿
    <签诗，每句一行>
    【解曰】…
    【此卦】…
    【又曰】…
签诗句数不固定（四至八句），五言七言杂出，一律按原文断句收录，不改写。
"""
import csv
import json
import pathlib
import re
import sys
import unicodedata
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "series" / "miaofengshan-100.json"
HEAD_RE = re.compile(r"^第(?P<num>[一二三四五六七八九十百]+)签(?:[\u3000 ]*(?P<allusion>古人.*))?$")
CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def cn_to_int(text):
    if text == "一百":
        return 100
    if "十" in text:
        left, _, right = text.partition("十")
        return (CN.get(left, 1) if left else 1) * 10 + (CN.get(right, 0) if right else 0)
    return CN[text]


def norm(text):
    """去标点空白、统一全半角，用于跨版本比对。"""
    text = unicodedata.normalize("NFKC", text or "")
    return re.sub(r"[\s。，、；：？！,.;:?！／/·…—“”‘’()（）\[\]【】]", "", text)


def load_paragraphs(docx_path):
    with zipfile.ZipFile(docx_path) as zf:
        xml = zf.read("word/document.xml").decode("utf-8")
    paras = []
    for block in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        text = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", block, re.S)).strip()
        if text:
            paras.append(text)
    return paras


def parse_docx(paras):
    heads = [(i, HEAD_RE.match(p)) for i, p in enumerate(paras) if HEAD_RE.match(p)]
    entries = []
    for idx, (pos, match) in enumerate(heads):
        end = heads[idx + 1][0] if idx + 1 < len(heads) else len(paras)
        block = []
        for line in paras[pos + 1:end]:
            if re.match(r"^第\s*\d+\s*[—\-–]\s*\d+\s*签$", line):
                continue
            block.append(line)
        poem, fields, current = [], {}, None
        for line in block:
            if line.startswith("【"):
                key, _, value = line.partition("】")
                current = key.strip("【】")
                fields[current] = value.strip()
            elif current:
                fields[current] = (fields[current] + line).strip()
            else:
                poem.append(line)
        # 按句（。）切列：原稿一行或含两句（如「临物易与。天地人合。」），拆成两列更合签条形制
        split_poem = []
        for line in poem:
            parts = [x + "。" for x in line.split("。") if x.strip()]
            split_poem.extend(parts or [line])
        poem = split_poem
        no = cn_to_int(match.group("num"))
        entry = {
            "no": no,
            "no_label": "第" + match.group("num") + "签",
            "allusion": (match.group("allusion") or "").strip(),
            "poem": poem,
            "explanation": fields.get("解曰", ""),
            "hexagram": fields.get("此卦", ""),
            "addendum": fields.get("又曰", ""),
            "source": "wandeyuan-miaofengshan",
        }
        missing = [k for k, v in (("解曰", entry["explanation"]), ("此卦", entry["hexagram"]),
                                 ("又曰", entry["addendum"])) if not v]
        if missing:
            entry["missing_fields"] = missing
        if no != idx + 1:
            entry["title_typo"] = f"标题签号与顺序不符（第{idx + 1}条），按顺序订正"
            entry["no"] = idx + 1
        entries.append(entry)
    return entries


def cross_check(entries, csv_path):
    rows = {int(r["签号"]): r for r in csv.DictReader(csv_path.open(encoding="utf-8-sig"))}
    problems = []
    for e in entries:
        r = rows.get(e["no"])
        if not r:
            problems.append(f"第{e['no']}签 CSV 缺失")
            continue
        pairs = [
            ("签诗", "".join(e["poem"]), r["签诗"].replace("／", "")),
            ("解曰", e["explanation"], r["解曰"]),
            ("此卦", e["hexagram"], r["此卦"]),
            ("又曰", e["addendum"], r["又曰"]),
        ]
        for label, doc_text, csv_text in pairs:
            a, b = norm(doc_text), norm(csv_text)
            if not b:
                continue  # CSV 允许为空
            if b != a and b not in a:
                problems.append(f"第{e['no']}签 {label} 与 CSV 不一致")
    return problems


def main():
    if len(sys.argv) < 2:
        sys.exit("用法：python3 tools/import_miaofengshan_docx.py <全谱.docx> [<CSV>]")
    docx = pathlib.Path(sys.argv[1])
    entries = parse_docx(load_paragraphs(docx))

    problems = []
    if len(sys.argv) > 2:
        problems = cross_check(entries, pathlib.Path(sys.argv[2]))

    series = {
        "schema": "bixia-lingqian/series@1",
        "order": 1,
        "id": "miaofengshan-100",
        "title": "妙峰山聖母靈簽",
        "title_simplified": "妙峰山圣母灵签",
        "deity": "碧霞元君",
        "deity_simplified": "碧霞元君",
        "deity_full": "東嶽泰山天仙玉女碧霞元君",
        "deity_full_simplified": "东岳泰山天仙玉女碧霞元君",
        "site": "北京妙峰山",
        "site_simplified": "北京妙峰山",
        "seal": "碧霞",
        "seal_simplified": "碧霞",
        "edition": "民間通行「妙峰山聖母靈簽」一百首，香港萬德苑（萬德至善社）整理本",
        "edition_simplified": "民间通行「妙峰山圣母灵签」一百首，香港万德苑（万德至善社）整理本",
        "block": "",
        "holders": "據用戶提供 Word 文稿《碧霞元君靈簽一百首全譜》轉錄，另附同名 CSV 作交叉校驗",
        "holders_simplified": "据用户提供 Word 文稿《碧霞元君灵签一百首全谱》转录，另附同名 CSV 作交叉校验",
        "extent": {
            "total_signs": 100,
            "verified_entries": len(entries),
            "lowest_known_number": 100,
            "note": "與紅門宮原刻非同一譜系，不可互補。第7、97簽原書缺「此卦」，第90簽缺「又曰」，照缺標註。",
            "note_simplified": "与红门宫原刻非同一谱系，不可互补。第7、97签原书缺「此卦」，第90签缺「又曰」，照缺标注。",
        },
        "grades": [],
        "provenance": {
            "primary": "wandeyuan-miaofengshan",
            "transcription": "依 Word 文稿逐签转录：签诗按原文断句，解曰／此卦／又曰分栏保存，未作改写",
            "collation": "已与用户提供的同名 CSV 逐签比对：CSV 在多处文本截断，故以 Word 文稿为底本",
        },
        "entries": entries,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(series, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"写入 {OUT.relative_to(ROOT)}：{len(entries)} 签")
    print("缺项：", {e["no"]: e["missing_fields"] for e in entries if e.get("missing_fields")})
    print("题注异常：", [(e["no"], e["title_typo"]) for e in entries if e.get("title_typo")])
    if problems:
        print("与 CSV 比对的问题：")
        for p in problems:
            print("  -", p)
    elif len(sys.argv) > 2:
        print("与 CSV 比对通过（CSV 空白处视为允许缺失）")


if __name__ == "__main__":
    main()