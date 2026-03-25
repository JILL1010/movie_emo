# services.py
import json
import os
import asyncio
from openai import AsyncOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from dotenv import load_dotenv

load_dotenv()

my_api_key = os.getenv("DeepSeek_Api_Key")

# 初始化异步的对讲机
client = AsyncOpenAI(
    api_key=my_api_key,
    base_url="https://api.deepseek.com"
)

# 注意这里变成了 async def
async def get_sentiment_from_llm(text: str) -> str:
    """
    不仅向大模型发送文本，还给它配备 MCP 工具箱。
    """
    # 1. 建立与 MCP 兵器库（mcp_movie_server.py）的连接
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"]
    )

    # 2. 启动异步的数据线连接
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 获取我们在兵器库里写的工具（search_movie_knowledge）
            mcp_tools = await session.list_tools()

            # 将 MCP 工具说明书，翻译成 OpenAI 听得懂的格式
            openai_tools = [{
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            } for tool in mcp_tools.tools]

            # 3. 第一轮对话：把“带工具箱的指令”发给大模型
            # 3. 第一轮对话：把“带工具箱的指令”发给大模型
            messages = [
                {"role": "system", "content": """你是一个极其冷酷的机器分类器，不是人类助手。
                 工作规则：
                 1. 遇到可能存在特殊含义的梗，务必先使用工具查询。
                 2. 无论用户的评论多么模糊、无论你是否确定，你最终【只能】输出“好评”或“差评”这四个字中的两个。
                 3. 绝对禁止输出任何解释、道歉、提问、标点符号或其他废话。如果不确定，就强行猜一个。违背此规则将导致系统崩溃。"""},
                {"role": "user", "content": f"请分析以下评论，只输出好评或差评：\n{text}"}
            ]

            response = await client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                tools=openai_tools, # 把工具箱递给它
                temperature=0.0
            )

            message = response.choices[0].message

            # 4. 核心高光时刻：检查大模型是否决定“使用工具”！
            if message.tool_calls:
                print("🚨 侦测到大模型请求使用工具！")
                
                # 把大模型的这个请求先存到历史记录里
                messages.append(message) 
                
                # 遍历大模型想要调用的所有工具
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    # 拿到大模型提取的参数（比如 {"keyword": "上海堡垒"}）
                    tool_args = json.loads(tool_call.function.arguments)
                    
                    print(f"🔧 正在执行工具: {tool_name}, 参数: {tool_args}")
                    
                    # 真正通过 MCP 协议呼叫本地工具！
                    tool_result = await session.call_tool(tool_name, tool_args)
                    result_text = tool_result.content[0].text
                    
                    print(f"✅ 工具返回结果: {result_text}")
                    
                    # 把本地查到的结果塞回给大模型
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result_text
                    })

                # 第二轮对话：大模型拿到背景知识后，给出最终结论
                final_response = await client.chat.completions.create(
                    model="deepseek-chat",
                    messages=messages,
                    temperature=0.0
                )
                return final_response.choices[0].message.content
                
            else:
                # 大模型觉得自己懂，没用工具直接回答了
                print("🧠 大模型觉得不需要查资料，直接输出了结果。")
                return message.content