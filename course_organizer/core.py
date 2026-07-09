"""
核心逻辑模块
负责：收集文件、生成整理计划、执行整理、生成报告
"""

import shutil
from pathlib import Path
from collections import Counter

from .rules import classify_file, get_all_categories


def collect_files(
    source_dir: Path,
    recursive: bool = False,
    include_suffixes: list = None,
    exclude_suffixes: list = None,
) -> list:
    """
    收集源目录中需要整理的文件

    Args:
        source_dir: 源目录 Path 对象
        recursive: 是否递归子目录
        include_suffixes: 只整理这些后缀（小写，带点，如 ['.py']）；None 表示不过滤
        exclude_suffixes: 排除这些后缀；None 表示不过滤

    Returns:
        文件 Path 对象列表
    """
    if recursive:
        all_files = [p for p in source_dir.rglob("*") if p.is_file()]
    else:
        all_files = [p for p in source_dir.iterdir() if p.is_file()]

    result = []
    for f in all_files:
        suffix = f.suffix.lower()

        # include 过滤：有白名单时只保留白名单内的
        if include_suffixes is not None and suffix not in include_suffixes:
            continue

        # exclude 过滤：黑名单内的跳过
        if exclude_suffixes is not None and suffix in exclude_suffixes:
            continue

        result.append(f)

    return result


def build_plan(files: list, source_dir: Path, target_dir: Path) -> list:
    """
    生成整理计划

    Args:
        files: 待整理文件 Path 列表
        source_dir: 源目录
        target_dir: 目标目录

    Returns:
        计划列表，每项是字典：
        {
            "src": 源文件 Path,
            "category": 分类目录名,
            "dest_name": 目标文件名（处理重名后）,
            "dest": 目标完整路径 Path,
        }
    """
    plan = []
    # 记录每个分类目录下已占用的文件名，用于重名检测
    # 初始化时先扫描目标目录中已存在的文件，避免覆盖
    used_names = {}
    for cat in get_all_categories():
        cat_dir = target_dir / cat
        if cat_dir.exists() and cat_dir.is_dir():
            used_names[cat] = {p.name for p in cat_dir.iterdir() if p.is_file()}
        else:
            used_names[cat] = set()

    for file_path in files:
        category = classify_file(file_path.name)
        dest_dir = target_dir / category

        # 计算不冲突的目标文件名
        final_name = _resolve_name(used_names[category], file_path.name)
        used_names[category].add(final_name)

        plan.append({
            "src": file_path,
            "category": category,
            "dest_name": final_name,
            "dest": dest_dir / final_name,
        })

    return plan


def _resolve_name(used: set, filename: str) -> str:
    """
    在同一分类目录内解决文件名冲突
    课程通知.txt -> 课程通知_1.txt -> 课程通知_2.txt ...
    """
    if filename not in used:
        return filename

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    i = 1
    while True:
        new_name = f"{stem}_{i}{suffix}"
        if new_name not in used:
            return new_name
        i += 1


def print_plan(plan: list, source_dir: Path, target_dir: Path) -> None:
    """终端打印整理计划（dry-run 预览用）"""
    print(f"\n{'=' * 50}")
    print(f"📋 整理计划预览（共 {len(plan)} 个文件）")
    print(f"源目录：{source_dir}")
    print(f"目标目录：{target_dir}")
    print(f"{'=' * 50}")

    # 按分类分组展示
    by_category = {}
    for item in plan:
        by_category.setdefault(item["category"], []).append(item)

    for cat in sorted(by_category.keys()):
        items = by_category[cat]
        print(f"\n[{cat}]  {len(items)} 个文件")
        for item in items:
            print(f"  {item['src'].name}  →  {cat}/{item['dest_name']}")

    # 统计
    counter = Counter(item["category"] for item in plan)
    print(f"\n{'=' * 50}")
    print("📊 分类统计：")
    for cat in sorted(counter.keys()):
        print(f"  {cat:<12} {counter[cat]} 个")
    print(f"{'=' * 50}\n")


def execute_plan(plan: list, mode: str = "copy") -> None:
    """
    执行整理计划

    Args:
        plan: 整理计划列表
        mode: 'copy' 复制（默认）或 'move' 移动
    """
    for item in plan:
        dest_path = item["dest"]
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        if mode == "move":
            shutil.move(str(item["src"]), str(dest_path))
        else:
            shutil.copy2(str(item["src"]), str(dest_path))


def generate_report(plan: list, mode: str, target_dir: Path) -> None:
    """
    在目标目录生成 整理报告.txt
    """
    target_dir.mkdir(parents=True, exist_ok=True)
    report_path = target_dir / "整理报告.txt"

    counter = Counter(item["category"] for item in plan)
    mode_text = "移动" if mode == "move" else "复制"

    lines = []
    lines.append("=" * 50)
    lines.append("         课程资料整理报告")
    lines.append("=" * 50)
    lines.append(f"执行模式：{mode_text}")
    lines.append(f"整理文件总数：{len(plan)}")
    lines.append("")

    lines.append("-" * 50)
    lines.append("一、文件明细")
    lines.append("-" * 50)
    for i, item in enumerate(plan, 1):
        lines.append(f"{i:>3}. {item['src']}")
        lines.append(f"     → {item['dest']}")
    lines.append("")

    lines.append("-" * 50)
    lines.append("二、分类统计")
    lines.append("-" * 50)
    for cat in get_all_categories():
        count = counter.get(cat, 0)
        lines.append(f"  {cat:<12} {count} 个")

    lines.append("")
    lines.append("=" * 50)

    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"✅ 整理报告已生成：{report_path}")


def generate_csv_report(plan: list, mode: str, target_dir: Path) -> None:
    """
    加分项：生成 CSV 格式的整理报告
    """
    import csv
    target_dir.mkdir(parents=True, exist_ok=True)
    csv_path = target_dir / "整理报告.csv"

    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["序号", "分类", "源文件路径", "目标文件路径"])
        for i, item in enumerate(plan, 1):
            writer.writerow([i, item["category"], str(item["src"]), str(item["dest"])])

    print(f"✅ CSV 报告已生成：{csv_path}")
