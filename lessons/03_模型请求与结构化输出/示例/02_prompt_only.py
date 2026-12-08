from agently import Agently

MODEL_BASE_URL = "<模型接口地址>"  # 例如 http://127.0.0.1:8000/v1
MODEL_NAME = "<模型ID>"  # 从模型服务的列表复制完整名称
MODEL_API_KEY = "<接口密钥>"  # 本地服务未开启验证时填 local

request = Agently.create_request()
request.set_settings("plugins.ModelRequester.OpenAICompatible", {
    "base_url": MODEL_BASE_URL,
    "model": MODEL_NAME,
    "api_key": MODEL_API_KEY,
    "request_options": {
        "temperature": 0.2,
        "max_tokens": 2048,
        # oMLX / Qwen 用此项关闭思考；其他服务不支持时删除这一项。
        "chat_template_kwargs": {"enable_thinking": False},
    },
})

raw = (
    request.input("请订3本A5横线本和2支黑色中性笔。备注：送到前台。")
    .info({"商品目录": [
        {"sku": "N001", "name": "A5横线笔记本", "stock": 10},
        {"sku": "P001", "name": "黑色中性笔", "stock": 5},
    ]})
    .instruct("按目录识别商品，保留原始数量，目录外需求放入 unresolved。"
              "只返回 JSON，不要代码围栏或额外说明。"
              "items 每项含字符串 sku 和正整数 quantity；"
              "note 为备注字符串，unresolved 为待确认字符串列表。")
    .get_result().get_text()
)
print(raw)


import json

try:
    order = json.loads(raw)
except json.JSONDecodeError as error:
    print("原始响应无法解析：", error)
else:
    print("JSON 语法可解析：", order)
