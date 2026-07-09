"""
分类规则模块
负责根据文件名（关键字 + 后缀）判断文件应该归入哪个目录
"""

# 作业类关键字：命中任一关键字即归入 homework，优先级高于后缀规则
HOMEWORK_KEYWORDS = ["作业", "练习", "实验", "任务"]

# 后缀 -> 目录名 的映射规则
EXTENSION_RULES = {
    # 课件
    ".ppt": "slides",
    ".pptx": "slides",
    ".key": "slides",
    # 代码
    ".py": "code",
    ".ipynb": "code",
    ".c": "code",
    ".cpp": "code",
    ".java": "code",
    # 数据
    ".csv": "data",
    ".xlsx": "data",
    ".json": "data",
    # 文档
    ".pdf": "documents",
    ".doc": "documents",
    ".docx": "documents",
    ".txt": "documents",
    ".md": "documents",
    # 图片
    ".png": "images",
    ".jpg": "images",
    ".jpeg": "images",
    ".gif": "images",
}


def classify_file(filename: str) -> str:
    """
    根据文件名判断分类目录名

    规则：
    1. 文件名包含作业关键字 -> homework（优先级最高）
    2. 后缀命中 EXTENSION_RULES -> 对应目录
    3. 都不命中 -> others

    Args:
        filename: 文件名（不含路径）

    Returns:
        分类目录名，如 homework / slides / code / others 等
    """
    # 规则1：关键字优先
    for kw in HOMEWORK_KEYWORDS:
        if kw in filename:
            return "homework"

    # 规则2：按后缀分类
    # 统一转小写，避免 .PNG / .Py 这类大小写问题
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    ext_with_dot = "." + ext if ext else ""

    if ext_with_dot in EXTENSION_RULES:
        return EXTENSION_RULES[ext_with_dot]

    # 规则3：无法识别归入 others
    return "others"


def get_all_categories() -> list:
    """返回所有可能的分类目录名（用于统计）"""
    cats = set(EXTENSION_RULES.values())
    cats.add("homework")
    cats.add("others")
    return sorted(cats)
