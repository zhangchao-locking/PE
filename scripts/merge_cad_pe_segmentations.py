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
from pe_cta.cad_pe import merge_case


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Merge CAD-PE part segmentations into a candidate binary mask per case. Verify PE semantics before training.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--cad-root", type=Path, default=Path("data/raw/CAD_PE_CADS/0012_cad_pe"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--case-id", default=None, help="Example: cad_pe_001. Omit to merge all cases with downloaded parts.")
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 image_dir，作为后续步骤使用的中间状态。
    image_dir = args.cad_root / "images"
    # 逐行说明：计算并保存 parts_root，作为后续步骤使用的中间状态。
    parts_root = args.cad_root / "segmentations"
    # 逐行说明：计算并保存 out_dir，作为后续步骤使用的中间状态。
    out_dir = args.cad_root / "labels_candidate"
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    out_dir.mkdir(parents=True, exist_ok=True)

    # 逐行说明：计算并保存 image_paths，作为后续步骤使用的中间状态。
    image_paths = sorted(image_dir.glob("*_0000.nii.gz"))
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if args.case_id:
        # 逐行说明：计算并保存 image_paths，作为后续步骤使用的中间状态。
        image_paths = [image_dir / f"{args.case_id}_0000.nii.gz"]
    # 逐行说明：计算并保存 merged_count，作为后续步骤使用的中间状态。
    merged_count = 0
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for image_path in image_paths:
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not image_path.exists():
            # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
            print(f"missing image: {image_path}")
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：计算并保存 case_id，作为后续步骤使用的中间状态。
        case_id = image_path.name.replace("_0000.nii.gz", "")
        # 逐行说明：计算并保存 case_parts，作为后续步骤使用的中间状态。
        case_parts = sorted((parts_root / case_id).glob("*.nii.gz"))
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not case_parts:
            # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
            print(f"skip {case_id}: no segmentation parts")
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：计算并保存 out_path，作为后续步骤使用的中间状态。
        out_path = out_dir / f"{case_id}.nii.gz"
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        merge_case(parts_root, image_path, out_path)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        merged_count += 1
        # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
        print(out_path)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Merged {merged_count} candidate cases")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print("WARNING: Candidate masks are not treated as verified PE labels. Copy reviewed masks to labels_verified before nnU-Net training.")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
