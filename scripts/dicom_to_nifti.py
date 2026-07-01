#!/usr/bin/env python3
# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import _bootstrap  # noqa: F401
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import dicom_series_to_nifti


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Convert a DICOM series directory to NIfTI.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--input", required=True, type=Path)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--output", required=True, type=Path)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--series-id", default=None)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--output-name", default=None)
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()
    # 逐行说明：计算并保存 outputs，作为后续步骤使用的中间状态。
    outputs = dicom_series_to_nifti(args.input, args.output, args.series_id, args.output_name)
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for output in outputs:
        # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
        print(output)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
