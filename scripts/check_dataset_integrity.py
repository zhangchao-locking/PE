#!/usr/bin/env python3
# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import csv
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import zipfile


# 逐行说明：定义 check_zip，封装一个可复用的流水线处理步骤。
def check_zip(path: Path) -> str:
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not path.exists() or path.stat().st_size == 0:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return "missing"
    # 逐行说明：进入受保护代码块，便于清晰报告依赖或数据异常。
    try:
        # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
        with zipfile.ZipFile(path) as archive:
            # 逐行说明：计算并保存 bad，作为后续步骤使用的中间状态。
            bad = archive.testzip()
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return "bad_zip_member:" + bad if bad else "ok"
    # 逐行说明：处理匹配到的异常分支，并给出可控的错误响应。
    except zipfile.BadZipFile:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return "bad_zip"


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Check downloaded public dataset files against the manifest.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/public_pe_datasets_manifest.csv"))
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 counts: dict[str, int]，作为后续步骤使用的中间状态。
    counts: dict[str, int] = {}
    # 逐行说明：计算并保存 failures: list[str]，作为后续步骤使用的中间状态。
    failures: list[str] = []
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with args.manifest.open("r", encoding="utf-8", newline="") as handle:
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for row in csv.DictReader(handle):
            # 逐行说明：计算并保存 path，作为后续步骤使用的中间状态。
            path = Path(row["path"])
            # 逐行说明：计算并保存 expected，作为后续步骤使用的中间状态。
            expected = int(row["size"] or 0)
            # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
            if not path.exists():
                # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
                status = "missing"
            # 逐行说明：在前置条件未命中时，继续检查下一类业务状态。
            elif expected and path.stat().st_size != expected:
                # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
                status = "size_mismatch"
            # 逐行说明：在前置条件未命中时，继续检查下一类业务状态。
            elif path.suffix.lower() == ".zip":
                # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
                status = check_zip(path)
            # 逐行说明：处理所有前置条件都未命中时的默认路径。
            else:
                # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
                status = "ok"
            # 逐行说明：计算并保存 counts[status]，作为后续步骤使用的中间状态。
            counts[status] = counts.get(status, 0) + 1
            # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
            if status != "ok":
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                failures.append(f"{status}: {path}")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Integrity counts: {counts}")
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for item in failures[:50]:
        # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
        print(item)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if len(failures) > 50:
        # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
        print(f"... {len(failures) - 50} more")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0 if not failures else 2


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
