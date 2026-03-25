from mcp.server.fastmcp import FastMCP
import random

mcp = FastMCP("MovieKnowledgeBase")

@mcp.tool()
def search_movie_knowledge(keyword: str) -> str:
    """
    当用户的电影评论中提到了特定的电影名字、导演或者著名的烂片梗时，
    调用此工具查询背景信息，以辅助判断情感是好评还是差评。
    """
    database = {
        "上海堡垒": "该电影被公认为国产科幻烂片，通常用来做负面比喻。",
        "诺兰": "克里斯托弗·诺兰，著名导演，作品通常被认为是高质量的神作。",
        "五毛特效": "网络流行语，指电影或电视剧的视觉特效非常粗糙、廉价，属于差评用语。",
        "阿凡达": "视觉特效的行业标杆，通常用来形容画面极其精美。",
        "神了": "说明内容十分离谱，让人无语，属于差评用语"
    }

    for key, info in database.items():
        if key in keyword:
            return f"检索到背景知识：关于'{key}'，{info}"
    
    return f"未检索到关于'{keyword}'的背景知识，请进根部字面意思进行情感推理"

if __name__ == "__main__":
    mcp.run()