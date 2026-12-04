from pathlib import Path
from agently import Agently
from dotenv import load_dotenv

SETTINGS_FILE = "configs/omlx.yaml"
TEXT = "本课环境准备记录：Python 3.11 已安装；Skills 尚未试读；本地模型尚未下载。"

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
Agently.load_settings("yaml_file", str(ROOT / SETTINGS_FILE),
                      auto_load_env=True)
agent = Agently.create_agent()
result = agent.input(TEXT).instruct("整理成已完成、待完成两组。").get_text()
print(result)
