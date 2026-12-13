# 数据格式

一部签谱一个文件，放在 `data/series/`；所有文献来源集中放在 `data/sources.json`。`tools/build.py` 把二者合并内联进 `index.html`。

## 签谱（series）

```json
{
  "schema": "bixia-lingqian/series@1",
  "id": "hongmengong-1791",
  "title": "紅門宮聖母靈籤",
  "title_simplified": "红门宫圣母灵签",
  "deity": "碧霞元君",
  "deity_full": "東嶽泰山天仙玉女碧霞元君",
  "deity_full_simplified": "东岳泰山天仙玉女碧霞元君",
  "site": "泰山紅門宮",
  "site_simplified": "泰山红门宫",
  "edition": "清乾隆五十六年（1791）泰安縣知縣嵇承群刊木版",
  "edition_simplified": "清乾隆五十六年（1791）泰安县知县嵇承群刊木版",
  "block": "籤版 25×24 厘米……",
  "block_simplified": "签版 25×24 厘米……",
  "holders": "籤版現存山東泰安民間收藏家手中",
  "holders_simplified": "签版现存山东泰安民间收藏家手中",
  "extent": {
    "total_signs": null,
    "verified_entries": 1,
    "lowest_known_number": 41,
    "note": "……",
    "note_simplified": "……"
  },
  "grades": ["上上", "上吉", "中吉", "中平", "中下", "下下"],
  "provenance": { "primary": "liu2026", "transcription": "……", "collation": "……" },
  "entries": []
}
```

### 字段说明

| 字段 | 说明 |
|---|---|
| `id` | 唯一标识，建议 `地点-年份` 或 `藏家-年份` |
| `title` / `title_simplified` | 谱名。缺 `_simplified` 时网页回退到原文 |
| `extent.total_signs` | 全谱签数。**不知道就填 `null`**，不要估算 |
| `extent.lowest_known_number` | 已见最大签号，用于说明「至少多少签」 |
| `extent.verified_entries` | 已收录签数（可与 `entries.length` 不同，用于标注残卷） |
| `grades` | 该谱使用的等第，按上→下排列 |
| `provenance` | 底本、移录方式、校勘文件位置 |

## 签条（entry）

```json
{
  "no": 41,
  "no_label": "第肆拾壹",
  "grade": "中平",
  "poem": ["俗情動止欲求高，", "柱使機心皓兩髦。", "守分但存天理在，", "福如東海水滔滔。"],
  "poem_simplified": ["俗情动止欲求高，", "……"],
  "explanation": "水善利於萬物……",
  "explanation_simplified": "水善利于万物……",
  "notes": [{ "topic": "利名", "reading": "頗有，終見遲遲" }],
  "notes_simplified": [{ "topic": "利名", "reading": "颇有，终见迟迟" }],
  "notes_verse": "利名頗有，終見遲遲。……",
  "notes_verse_simplified": "利名颇有，终见迟迟。……",
  "editorial_notes": ["「柱使機心」疑當作「枉使機心」……"],
  "source": "liu2026"
}
```

| 字段 | 说明 |
|---|---|
| `no` | 签号（阿拉伯数字），用于排序与「今日一签」定位 |
| `no_label` | 原刻写法（如「第肆拾壹」），无则网页自动生成「第 N 签」 |
| `poem` | 签诗，一行一句，**保留原标点** |
| `notes` | 注曰的分条结果，仅为便读；`notes_verse` 保留连书原文 |
| `editorial_notes` | 校记，一条一句，展示在「校记」折叠区 |
| `source` | 指向 `data/sources.json` 的键 |

## 来源（sources）

```json
{
  "schema": "bixia-lingqian/sources@1",
  "sources": {
    "liu2026": {
      "type": "论文",
      "citation": "劉金寶：〈碧霞元君信俗與〈紅門宮聖母靈籤〉〉，《弘道》2026年第2期，頁127—135。",
      "citation_simplified": "刘金宝：……",
      "url": "https://…",
      "note": "……",
      "note_simplified": "……"
    }
  }
}
```

`type` 建议取值：`论文`、`实物`、`抄本`、`调查记录`、`小说`、`宫观公告`、`拓片`、`访谈`。

## 网页导入

「签谱」页底部可导入单个 series JSON（结构同上，`entries` 非空即可）。导入结果存在浏览器 `localStorage`，仅本机可见；要长期保存请提 PR 到 `data/series/`。

## 校验

```bash
python3 tools/build.py   # schema 不符或 entries 为空会直接报错退出
```
## 可选字段（多签系通用）

观音一系与红门宫一系的字段不完全相同，渲染器按「有则显示」处理，缺项不补。

| 字段 | 用于 | 说明 |
|---|---|---|
| `short` / `short_simplified` | 通用 | 签谱条上的短名，如「妙峰山」 |
| `palace` | 观音 | 宫位，如「子宫」 |
| `allusion` | 观音 | 典故，如「钟离成道」 |
| `meaning` | 观音 | 【诗意】卦象总评 |
| `intents` | 观音 | 【圣意】分项断语，`[{topic, reading}]`，渲染为「圣意」表 |
| `gist` | 观音 | 【白话大意】 |
| `tip` | 观音 | 【提醒】 |
| `hexagram` | 妙峰山 | 【此卦】卦象与取舍 |
| `addendum` | 妙峰山 | 【又曰】补充诗断 |
| `notes` | 红门宫 | 注曰分条，渲染为「注曰」表 |
| `notes_verse` | 红门宫 | 注曰连书原文 |
| `missing_fields` | 通用 | 来源本身缺的项，如 `["圣意"]`，页面提示「原书缺此项，此处不补写」 |
| `title_typo` | 通用 | 标题讹字说明，如末签「第十十签」订正为第一百签 |

`slipHTML()` 的显示顺序固定为：题名与等第 → 宫位/典故 → 签诗 → 诗意 → 解曰 → 圣意／注曰 → 此卦 → 又曰 → 白话大意 → 提醒 → 校记 → 讹字与缺项提示 → 出处。

签诗版式自适应：句数 ≤ 6 且单句 ≤ 8 字时竖排（右起），否则改横排居中——妙峰山谱多四言散句，硬竖排会长短悬殊。
