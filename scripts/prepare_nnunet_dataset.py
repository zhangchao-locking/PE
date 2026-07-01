#!/usr/bin/env python3
# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import shutil
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import _bootstrap  # noqa: F401
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.dataset import read_records


# 逐行说明：定义 copy_case，封装一个可复用的流水线处理步骤。
def copy_case(src: str, dst: Path) -> None:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    dst.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    shutil.copyfile(src, dst)


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Prepare nnU-Net v2 dataset folders from the project case index.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--case-index", type=Path, default=Path("data/manifests/case_index.csv"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--out-dir", type=Path, default=Path("data/nnunet/Dataset501_LowDoseCTPAPE"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--splits", nargs="+", default=["public_pretrain", "inhouse_adaptation"])
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--include-missing-labels", action="store_true")
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 records，作为后续步骤使用的中间状态。
    records = read_records(args.case_index)
    # 逐行说明：计算并保存 train_records，作为后续步骤使用的中间状态。
    train_records = [r for r in records if r.split in set(args.splits)]
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not args.include_missing_labels:
        # 逐行说明：计算并保存 train_records，作为后续步骤使用的中间状态。
        train_records = [r for r in train_records if r.status == "available" and r.label_path and Path(r.label_path).exists()]

    # 逐行说明：计算并保存 images_tr，作为后续步骤使用的中间状态。
    images_tr = args.out_dir / "imagesTr"
    # 逐行说明：计算并保存 labels_tr，作为后续步骤使用的中间状态。
    labels_tr = args.out_dir / "labelsTr"
    # 逐行说明：计算并保存 copied，作为后续步骤使用的中间状态。
    copied = 0
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for record in train_records:
        # 逐行说明：计算并保存 image_dst，作为后续步骤使用的中间状态。
        image_dst = images_tr / f"{record.case_id}_0000.nii.gz"
        # 逐行说明：计算并保存 label_dst，作为后续步骤使用的中间状态。
        label_dst = labels_tr / f"{record.case_id}.nii.gz"
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        copy_case(record.image_path, image_dst)
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if record.label_path and Path(record.label_path).exists():
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            copy_case(record.label_path, label_dst)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        copied += 1

    # 逐行说明：计算并保存 dataset_json，作为后续步骤使用的中间状态。
    dataset_json = {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "channel_names": {"0": "CTPA_PE_window_CLAHE_or_raw"},
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "labels": {"background": 0, "pulmonary_embolus": 1},
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "numTraining": copied,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "file_ending": ".nii.gz",
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "name": args.out_dir.name,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "description": "Low-dose CTPA PE segmentation prepared from public pretraining and in-house adaptation data.",
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "reference": "Technical Plan V3.0",
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "licence": "Research only; check source dataset licences.",
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "release": "0.1",
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    args.out_dir.mkdir(parents=True, exist_ok=True)
    # 逐行说明：开始构造多行结构，使配置或参数更清晰。
    (args.out_dir / "dataset.json").write_text(json.dumps(dataset_json, ensure_ascii=False, indent=2), encoding="utf-8")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Prepared {copied} training cases at {args.out_dir}")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
