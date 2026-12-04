from agently import Agently
from model_config import MODEL_SETTINGS

TEXT = "本课环境准备记录：Python 3.11 已安装；Skills 尚未试读；本地模型尚未下载。"

Agently.set_settings("OpenAICompatible", MODEL_SETTINGS)
agent = Agently.create_agent()
result = agent.input(TEXT).instruct("整理成已完成、待完成两组。").get_text()
print(result)
