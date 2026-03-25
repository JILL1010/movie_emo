from openai import OpenAI

client = OpenAI(
    api_key = "sk-02ee31a1a3164535ac45e2229b85796c",
    base_url = "https://api.deepseek.com"
)

def get_sentiment_from_llm(text: str) -> str:
    response = client.chat.completions.create(
        model = "deepseek-chat",
        messages = [
            {"role":"system", "content":"你是一个情感分析师，你要分析以下电影评论是“好评”还是“坏评”。你只能回答这两个词之一，绝对不能说其他废话。"},
            {"role":"user", "content":text}
        ],
        temperature = 0.0
    )
    return response.choices[0].message.content