# 课程资料整理器（Course Materials Organizer）

一个用 Python 编写的命令行小工具，可以自动把一个目录中的课程资料按类型整理到不同文件夹。

## 项目结构

```
02_course_materials_organizer/
├── main.py                      # 入口文件（argparse 解析命令行参数）
├── README.md                    # 说明文档
├── 题目与要求.md                 # 题目原文
├── course_organizer/            # 核心包
│   ├── __init__.py              # 包初始化
│   ├── core.py                  # 核心逻辑：收集文件、生成计划、执行、报告
│   └── rules.py                 # 分类规则：关键字 + 后缀映射
└── sample_materials/            # 示例资料（用于测试）
    ├── Python第01讲_基础语法.pptx
    ├── Python第01讲_课堂代码.py
    ├── Python第01讲_作业说明.pdf
    ├── NumPy数组练习.ipynb
    ├── 成绩样例.csv
    ├── 课程通知.txt
    ├── 学生问题记录.md
    ├── 截图_环境配置.png
    └── 未分类文件.xyz
```

## 快速开始

### 1. 预览整理计划（dry-run，不真正操作文件）

```bash
python main.py --source sample_materials --target organized_materials --dry-run
```

### 2. 正式整理（复制模式，默认）

```bash
python main.py --source sample_materials --target organized_materials
```

整理完成后，目标目录会生成 `整理报告.txt`。

## 命令行参数

| 参数 | 说明 |
|------|------|
| `--source` | **必填**，原始资料所在目录 |
| `--target` | **必填**，整理后的目标目录 |
| `--dry-run` | 只预览计划，不创建文件/目录 |
| `--mode` | `copy`（默认，复制）或 `move`（移动） |
| `--recursive` | 递归整理子目录中的文件 |
| `--include` | 只整理指定后缀，如 `--include .py .ipynb` |
| `--exclude` | 排除指定后缀，如 `--exclude .png` |
| `--csv-report` | 同时生成 CSV 格式的整理报告 |

## 分类规则

### 优先级：关键字 > 后缀

**1. 关键字规则（最高优先级）**

文件名包含以下任一关键字 → 归入 `homework` 目录：
- 作业、练习、实验、任务

**2. 后缀规则**

| 类型 | 目录 | 后缀 |
|------|------|------|
| 课件 | `slides` | .ppt .pptx .key |
| 代码 | `code` | .py .ipynb .c .cpp .java |
| 数据 | `data` | .csv .xlsx .json |
| 文档 | `documents` | .pdf .doc .docx .txt .md |
| 图片 | `images` | .png .jpg .jpeg .gif |
| 其他 | `others` | 无法识别的后缀 |

### 示例

- `Python第01讲_作业说明.pdf` → `homework/`（含"作业"关键字，优先级高于 .pdf）
- `NumPy数组练习.ipynb` → `homework/`（含"练习"关键字）
- `成绩样例.csv` → `data/`
- `未分类文件.xyz` → `others/`

## 安全特性

1. **默认复制不删除**：原文件保留，不做移动操作
2. **dry-run 预览**：先看计划再执行，避免误操作
3. **同名自动改名**：目标目录已有同名文件时，自动追加 `_1`、`_2` 后缀，不会覆盖

## 运行示例

### 命令 1：预览模式

```bash
python main.py --source sample_materials --target organized_materials --dry-run
```

输出：
```
==================================================
📋 整理计划预览（共 9 个文件）
源目录：.../sample_materials
目标目录：.../organized_materials
==================================================

[code]  1 个文件
  Python第01讲_课堂代码.py  →  code/Python第01讲_课堂代码.py

[data]  1 个文件
  成绩样例.csv  →  data/成绩样例.csv

[documents]  2 个文件
  课程通知.txt  →  documents/课程通知.txt
  学生问题记录.md  →  documents/学生问题记录.md

[homework]  2 个文件
  Python第01讲_作业说明.pdf  →  homework/Python第01讲_作业说明.pdf
  NumPy数组练习.ipynb  →  homework/NumPy数组练习.ipynb

[images]  1 个文件
  截图_环境配置.png  →  images/截图_环境配置.png

[others]  1 个文件
  未分类文件.xyz  →  others/未分类文件.xyz

[slides]  1 个文件
  Python第01讲_基础语法.pptx  →  slides/Python第01讲_基础语法.pptx

==================================================
📊 分类统计：
  code         1 个
  data         1 个
  documents    2 个
  homework     2 个
  images       1 个
  others       1 个
  slides       1 个
==================================================

ℹ️  预览模式（--dry-run）：未创建任何文件或目录。
```

### 命令 2：正式整理

```bash
python main.py --source sample_materials --target organized_materials
```

输出：
```
🚀 开始整理（模式：copy）...
✅ 已整理 9 个文件到 .../organized_materials
✅ 整理报告已生成：.../organized_materials/整理报告.txt

🎉 整理完成！
```

## 这个项目体现了 Python 的哪些作用？

1. **快速编写自动化脚本**：几十行代码就能完成文件批量整理，替代手动拖拽分类
2. **适合处理文件、路径和批量任务**：`pathlib.Path` 让路径操作清晰安全，`shutil` 一行完成复制/移动
3. **用字典、函数、模块组织规则**：
   - 字典 `EXTENSION_RULES` 保存后缀→目录映射，增删规则只需改字典
   - 函数拆分：`classify_file` 只管分类，`build_plan` 只管生成计划，`execute_plan` 只管执行
   - 模块拆分：`rules.py` 存规则，`core.py` 存逻辑，`main.py` 管入口，职责清晰
4. **命令行参数让程序更灵活**：`argparse` 让同一个程序支持预览/执行、复制/移动、递归/非递归等多种模式，不用改代码

## 加分功能

已实现全部加分项：

- ✅ `--mode move` 移动模式
- ✅ `--recursive` 递归整理子目录
- ✅ `--include` 只整理指定后缀
- ✅ `--exclude` 排除指定后缀
- ✅ `--csv-report` CSV 格式报告
