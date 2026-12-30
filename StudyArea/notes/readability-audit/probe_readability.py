# paper2html 页面中文可读性探针（确定性，可复用）
# 口径：正文文本（去 script/style/pre/code/表格数字密集区可选保留），
#       按 。！？；切句，句长 = 非空白字符数。输出中位句长、>60 字与 >90 字占比。
import re
import sys
import json
import statistics
from html.parser import HTMLParser

DROP_TAGS = {"script", "style", "pre", "code", "svg", "head"}
SENT_SPLIT = "。！？；"


class TextExtract(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.drop_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in DROP_TAGS:
            self.drop_depth += 1
        if tag in ("br", "p", "li", "blockquote", "figcaption", "h1", "h2",
                   "h3", "h4", "h5", "h6", "td", "tr", "section"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in DROP_TAGS and self.drop_depth:
            self.drop_depth -= 1

    def handle_data(self, data):
        if not self.drop_depth:
            self.parts.append(data)


def probe(path):
    html = open(path, encoding="utf-8").read()
    p = TextExtract()
    p.feed(html)
    text = "".join(p.parts)
    # 切句：先按换行断块（标题、单元格不算句），块内按终止符切
    sentences = []
    for block in text.split("\n"):
        block = block.strip()
        if not block:
            continue
        buf = []
        for ch in block:
            buf.append(ch)
            if ch in SENT_SPLIT:
                s = "".join(buf).strip()
                if s:
                    sentences.append(s)
                buf = []
        tail = "".join(buf).strip()
        if tail:
            sentences.append(tail)
    # 只统计含中文的句子（排除纯英文引语/链接）
    cn = [s for s in sentences if re.search(r"[\u4e00-\u9fff]", s)]
    lens = [len(re.sub(r"\s", "", s)) for s in cn]
    if not lens:
        return {"sentences": 0}
    n = len(lens)
    return {
        "sentences": n,
        "median": statistics.median(lens),
        "over60": round(100 * sum(1 for x in lens if x > 60) / n, 1),
        "over90": round(100 * sum(1 for x in lens if x > 90) / n, 1),
    }


if __name__ == "__main__":
    results = {}
    for path in sys.argv[1:]:
        results[path.split("/")[-2]] = probe(path)
    print(json.dumps(results, ensure_ascii=False, indent=1))
