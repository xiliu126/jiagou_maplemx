from agently import Agently

TEXT = "本课环境准备记录：Python 3.11 已安装；Skills 尚未试读；本地模型尚未下载。"

Agently.set_settings("OpenAICompatible", {
    "base_url": "http://127.0.0.1:8000/v1",
    "api_key": "local",
    "model": "替换为本地模型ID",
})
agent = Agently.create_agent()
result = agent.input(TEXT).instruct("整理成已完成、待完成两组。").get_text()
print(result)
