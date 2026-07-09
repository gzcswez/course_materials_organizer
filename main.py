"""
课程资料整理器 - 入口文件
用法：
    python main.py --source sample_materials --target organized_materials --dry-run
    python main.py --source sample_materials --target organized_materials
"""

import argparse
import sys
from pathlib import Path

# 把项目根目录加入 sys.path，保证包导入正常
sys.path.insert(0, str(Path(__file__).parent))

from course_organizer import (
    collect_files,
    build_plan,
    print_plan,
    execute_plan,
    generate_report,
    generate_csv_report,
)


def _normalize_suffixes(suffix_list: list) -> list:
    """把用户输入的后缀统一为小写带点格式，例如 'py' -> '.py'"""
    if not suffix_list:
        return None
    result = []
    for s in suffix_list:
        s = s.lower().strip()
        if not s.startswith("."):
            s = "." + s
        result.append(s)
    return result


def parse_args():
    parser = argparse.ArgumentParser(
        description="课程资料整理器：按类型自动整理课程文件"
    )

    # 基础参数
    parser.add_argument(
        "--source", required=True,
        help="原始课程资料所在目录",
    )
    parser.add_argument(
        "--target", required=True,
        help="整理后的目标目录",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="只预览整理计划，不真正复制或移动文件",
    )

    # 加分项参数
    parser.add_argument(
        "--mode", choices=["copy", "move"], default="copy",
        help="整理模式：copy（复制，默认）/ move（移动）",
    )
    parser.add_argument(
        "--recursive", action="store_true",
        help="递归整理子目录中的文件",
    )
    parser.add_argument(
        "--include", nargs="*", default=None,
        help="只整理指定后缀的文件，如 --include .py .ipynb",
    )
    parser.add_argument(
        "--exclude", nargs="*", default=None,
        help="排除指定后缀的文件，如 --exclude .png",
    )
    parser.add_argument(
        "--csv-report", action="store_true",
        help="同时生成 CSV 格式的整理报告",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    source_dir = Path(args.source).resolve()
    target_dir = Path(args.target).resolve()

    # 校验源目录存在
    if not source_dir.exists() or not source_dir.is_dir():
        print(f"❌ 源目录不存在：{source_dir}")
        sys.exit(1)

    # 规范化后缀参数
    include_suffixes = _normalize_suffixes(args.include)
    exclude_suffixes = _normalize_suffixes(args.exclude)

    # 1. 收集文件
    files = collect_files(
        source_dir,
        recursive=args.recursive,
        include_suffixes=include_suffixes,
        exclude_suffixes=exclude_suffixes,
    )

    if not files:
        print("⚠️  源目录中没有找到可整理的文件。")
        sys.exit(0)

    # 2. 生成整理计划
    plan = build_plan(files, source_dir, target_dir)

    # 3. dry-run：只打印计划，不执行
    if args.dry_run:
        print_plan(plan, source_dir, target_dir)
        print("ℹ️  预览模式（--dry-run）：未创建任何文件或目录。")
        return

    # 4. 执行整理
    print(f"\n🚀 开始整理（模式：{args.mode}）...")
    execute_plan(plan, mode=args.mode)
    print(f"✅ 已整理 {len(plan)} 个文件到 {target_dir}")

    # 5. 生成报告
    generate_report(plan, args.mode, target_dir)
    if args.csv_report:
        generate_csv_report(plan, args.mode, target_dir)

    print("\n🎉 整理完成！")


if __name__ == "__main__":
    main()
