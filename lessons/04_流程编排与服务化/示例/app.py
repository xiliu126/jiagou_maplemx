from agently import Agently

MODEL_BASE_URL = "<模型接口地址>"  # 例如 http://127.0.0.1:8000/v1
MODEL_NAME = "<模型ID>"  # 从模型服务列表复制完整名称
MODEL_API_KEY = "<接口密钥>"  # 按模型服务要求填写


def create_request():
    request = Agently.create_request()
    request.set_settings("plugins.ModelRequester.OpenAICompatible", {
        "base_url": MODEL_BASE_URL,
        "model": MODEL_NAME,
        "api_key": MODEL_API_KEY,
        "request_options": {"temperature": 0.2, "max_tokens": 4096},
    })
    return request


def split_topics(meeting_text):
    parts = meeting_text.strip().split("\n## ")
    topics = []
    for section in parts[1:]:
        title = section.splitlines()[0]
        topics.append({
            "topic": title.strip(),
            "source": parts[0] + "\n## " + section,
        })
    return topics


async def summarize_topic(topic):
    content = await (
        create_request().input(topic["source"])
        .instruct("整理当前议题的纪要和待办，区分建议与已形成的决定。")
        .output({
            "minutes": (str, "这一议题的讨论要点和已形成的决定"),
            "todos": ([{
                "task": (str, "原文已约定的待办内容"),
                "owner": (str, "原文负责人，未指定则为空字符串"),
                "deadline": (str, "原文完成时间，未指定则为空字符串"),
            }], "当前议题的全部待办，负责人或时间未定也保留；没有则为空列表"),
        })
        .async_start(ensure_all_keys=True, max_retries=2)
    )
    return {"topic": topic["topic"],
            "minutes": content["minutes"], "todos": content["todos"]}


async def run_minutes_sequential(meeting_text):
    topics = split_topics(meeting_text)
    results = []
    for topic in topics:
        result = await summarize_topic(topic)
        results.append(result)
    return {"topics": results}


from agently import TriggerFlow


def split(data):
    return split_topics(data.value)


async def summarize(data):
    return await summarize_topic(data.value)


async def finish(data):
    await data.async_set_state("result", {"topics": data.value})


flow = TriggerFlow(name="meeting-by-topic")
(
    flow.to(split)
    .for_each(concurrency=2)
        .to(summarize)
    .end_for_each()
    .to(finish)
)


async def run_minutes(meeting_text):
    state = await flow.async_start(meeting_text)
    return state["result"]


from fastapi import Body, FastAPI

app = FastAPI()


@app.post("/minutes")
async def create_minutes(text: str = Body(embed=True)):
    return await run_minutes(text)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
