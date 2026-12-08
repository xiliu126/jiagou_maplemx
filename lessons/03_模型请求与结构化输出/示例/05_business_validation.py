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

def check_draft(order, context):
    catalog = ["N001", "P001"]
    for item in order["items"]:
        if type(item["quantity"]) is not int or item["quantity"] <= 0:
            return {"ok": False, "reason": "quantity 必须是正整数。"}
        if item["sku"] not in catalog:
            return {"ok": False, "reason": "商品编号必须来自目录，目录外需求放入 unresolved。"}
    return {"ok": True}


draft = (
    request.input("请订3本A5横线本和2支黑色中性笔。备注：送到前台。")
    .info({"商品目录": [
        {"sku": "N001", "name": "A5横线笔记本"},
        {"sku": "P001", "name": "黑色中性笔"},
    ]})
    .instruct("按目录识别商品并合并数量，保留客户原始需求数量；"
              "目录外需求写入 unresolved，不编造编号。")
    .output({
        "items": [{"sku": (str, "商品编号"), "quantity": (int, "需求数量，正整数")}],
        "note": (str, "客户备注，没有时为空字符串"),
        "unresolved": ([str], "待确认事项，没有时为空列表"),
    })
    .start(ensure_all_keys=True, max_retries=2,
           validate_handler=check_draft)
)
print("提取的客户需求：", draft)
