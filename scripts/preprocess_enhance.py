#!/usr/bin/env python3
# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import _bootstrap  # noqa: F401
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.config import PreprocessConfig
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.preprocess import preprocess_ct_file


# 逐行说明：定义 infer_output_path，封装一个可复用的流水线处理步骤。
def infer_output_path(input_path: Path, output: Path) -> Path:
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if output.suffix:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return output
    # 逐行说明：计算并保存 name，作为后续步骤使用的中间状态。
    name = input_path.name
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if name.endswith(".nii.gz"):
        # 逐行说明：计算并保存 stem，作为后续步骤使用的中间状态。
        stem = name[:-7]
    # 逐行说明：处理所有前置条件都未命中时的默认路径。
    else:
        # 逐行说明：计算并保存 stem，作为后续步骤使用的中间状态。
        stem = input_path.stem
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return output / f"{stem}_preprocessed.nii.gz"


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Resample and enhance CTPA volumes for PE modeling.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--input", required=True, type=Path)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--output", required=True, type=Path)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--target-spacing", nargs=3, type=float, default=(1.0, 1.0, 1.0), metavar=("SX", "SY", "SZ"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--hu-clip", nargs=2, type=float, default=(-1000.0, 1000.0))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--window-center", type=float, default=100.0)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--window-width", type=float, default=700.0)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--no-clahe", action="store_true")
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 config，作为后续步骤使用的中间状态。
    config = PreprocessConfig(
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        target_spacing=tuple(args.target_spacing),
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        hu_clip=tuple(args.hu_clip),
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        pe_window_center=args.window_center,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        pe_window_width=args.window_width,
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    )
    # 逐行说明：计算并保存 out_path，作为后续步骤使用的中间状态。
    out_path = infer_output_path(args.input, args.output)
    # 逐行说明：计算并保存 output, metadata，作为后续步骤使用的中间状态。
    output, metadata = preprocess_ct_file(args.input, out_path, config, apply_clahe=not args.no_clahe)
    # 逐行说明：计算并保存 meta_path，作为后续步骤使用的中间状态。
    meta_path = output.with_suffix("").with_suffix(".json") if output.name.endswith(".nii.gz") else output.with_suffix(".json")
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(output)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(meta_path)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
