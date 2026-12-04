from agently import Agently

BASE_URL = "http://127.0.0.1:8000/v1"
API_KEY = "local"
MODEL = "替换为本地模型ID"
TEXT = "本课环境准备记录：Python 3.11 已安装；Skills 尚未试读；本地模型尚未下载。"

Agently.set_settings("OpenAICompatible", {
    "base_url": BASE_URL,
    "api_key": API_KEY,
    "model": MODEL,
})
agent = Agently.create_agent()
result = agent.input(TEXT).instruct("整理成已完成、待完成两组。").get_text()
print(result)
