# -*- coding: utf-8 -*-
"""从盐田港2025年报中提取"第三节 管理层讨论与分析"，输出结构化纯文本。

说明：原PDF为文本型PDF（有完整文字层），无需OCR。这里模拟 mineru 的 txt
解析模式：直接抽取文字层 -> 去页眉/纯页码行 -> 保留标题层级 -> 合并断行。
"""
import re
from pypdf import PdfReader

SRC = r"C:\Users\64657\Downloads\盐 田 港：2025年年度报告.pdf"
OUT = r"C:\Users\64657\WorkBuddy\2026-12-11-17-05-01\盐田港2025年报_管理层讨论与分析.txt"

# 第三节正文：PDF 第10-33页（1-based），对应报告标注页20-43
START, END = 10, 33

HEADER = "深圳市盐田港股份有限公司 2025年年度报告全文"

reader = PdfReader(SRC)
raw_pages = []
for i in range(START - 1, END):
    raw_pages.append(reader.pages[i].extract_text() or "")

# 逐页清洗
cleaned_lines = []
for text in raw_pages:
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        # 去页眉
        if s == HEADER or "2025年年度报告全文" in s and "深圳市盐田港" in s:
            continue
        # 去纯页码行（如 "20"、"21"）
        if re.fullmatch(r"\d{1,3}", s):
            continue
        cleaned_lines.append(s)

# 合并被 PDF 换行拆断的句子：
# 规则：若当前行以标点/字母数字结尾且下一行不是新标题/新编号，则拼接
title_patterns = [
    re.compile(r"^第[一二三四五六七八九十]+节"),
    re.compile(r"^[一二三四五六七八九十]+、"),
    re.compile(r"^（[一二三四五六七八九十]+）"),
    re.compile(r"^\d+[\.、]"),
    re.compile(r"^[（(]\d+[)）]"),
]

def is_new_block(line):
    return any(p.match(line) for p in title_patterns)

merged = []
buf = ""

def flush():
    global buf
    if buf:
        merged.append(buf)
        buf = ""

for line in cleaned_lines:
    # 标题行：先冲掉缓冲，标题本身独占一行，不与正文拼接
    if is_new_block(line):
        flush()
        merged.append(line)
        continue
    if not buf:
        buf = line
        continue
    # 上一行以句末标点结尾 -> 另起一行；否则视为断行拼接
    if re.search(r"[。；：？！;:]$", buf):
        flush()
        buf = line
    else:
        buf += line
flush()

# 组装输出
sep = "=" * 60
header_block = (
    "深圳市盐田港股份有限公司 2025年年度报告\n"
    "第三节 管理层讨论与分析\n"
    "（报告原文标注页 20-43，PDF 第 10-33 页）\n"
    + sep + "\n\n"
)
body = "\n".join(merged).strip() + "\n"
result = header_block + body

with open(OUT, "w", encoding="utf-8") as f:
    f.write(result)

print("OUT:", OUT)
print("PAGES:", START, "-", END)
print("LINES:", len(merged))
print("CHARS:", len(result))
