"""输出样例对照：正常输入、解析失败与校验失败分开，不调用模型。"""
import json
import re
import json5
from pathlib import Path

cases_file = Path(__file__).parent / "data/output_cases.json"
cases = json.loads(cases_file.read_text(encoding="utf-8"))
for case in cases:
    raw = case["text"]
    print("\n【输出样例】", case["name"], "—", case["category"])
    print(raw)

    # 常见做法：取出 json 代码围栏中的内容，再解析。
    match = re.search(r"```json\s*(.*?)```", raw, flags=re.S)
    candidates = {"原文": raw}
    if match:
        candidates["提取 json 代码围栏"] = match.group(1)
    else:
        print("没有找到 json 代码围栏")

    # 另外两种简单提取方式，用同一批文本比较。
    start = raw.find("{")
    end = raw.rfind("}")
    candidates["首尾大括号截取"] = raw[start:end + 1]
    match = re.search(r"\{.*?\}", raw, flags=re.S)
    if match:
        candidates["非贪婪大括号匹配"] = match.group()

    for method, text in candidates.items():
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            print(method, "→ JSON 解析失败：", error.msg)
        else:
            print(method, "→ JSON 解析成功；字段和业务规则还要检查", data)

# 全局改引号会同时改动客户原话。
print("\n【简单替换】中文结构引号与客户原话")
raw = """{"items":[{"sku":"N001","quantity":3},{"sku":"P001","quantity":2}],
 “note”: "客户说“放前台”",
 "unresolved":[]}"""
text = raw.replace("“", '"').replace("”", '"')
print("替换后：", text)
try:
    json.loads(text)
except json.JSONDecodeError as error:
    print("仍不能解析：", error.msg)

# 不能把网址中的 // 当成注释的开头。
print("\n【删注释】网址也是业务内容")
raw = """{"items":[{"sku":"N001","quantity":3},{"sku":"P001","quantity":2}],
 "note":"详情见 https://shop.test/a", // 客户备注
 "unresolved":[]}"""
text = re.sub(r"//.*", "", raw)
print("正则处理后：", text)
try:
    json.loads(text)
except json.JSONDecodeError as error:
    print("网址被截断，不能解析：", error.msg)

order = json5.loads(raw)
print("按 JSON5 读取，保留原值：", order)
print("语法兼容后仍需检查字段、类型和业务条件。")
