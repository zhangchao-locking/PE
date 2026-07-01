#!/usr/bin/env python3
# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import csv
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import _bootstrap  # noqa: F401
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.config import PostprocessConfig
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.dataset import read_records
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.metrics import classification_metrics, segmentation_metrics
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.postprocess import filter_components


# 逐行说明：定义 read_mask，封装一个可复用的流水线处理步骤。
def read_mask(path: Path) -> sitk.Image:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(sitk.ReadImage(str(path)) > 0, sitk.sitkUInt8)


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="Evaluate PE masks against available labels.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--case-index", type=Path, default=Path("data/manifests/case_index.csv"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--pred-dir", type=Path, required=True)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--out", type=Path, default=Path("reports/evaluation.json"))
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 rows，作为后续步骤使用的中间状态。
    rows = []
    # 逐行说明：计算并保存 class_rows，作为后续步骤使用的中间状态。
    class_rows = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for record in read_records(args.case_index):
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not record.label_path or not Path(record.label_path).exists():
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：计算并保存 pred_path，作为后续步骤使用的中间状态。
        pred_path = args.pred_dir / f"{record.case_id}.nii.gz"
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not pred_path.exists():
            # 逐行说明：计算并保存 pred_path，作为后续步骤使用的中间状态。
            pred_path = args.pred_dir / f"{record.case_id}_pe_mask.nii.gz"
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not pred_path.exists():
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：计算并保存 pred，作为后续步骤使用的中间状态。
        pred = read_mask(pred_path)
        # 逐行说明：计算并保存 gt，作为后续步骤使用的中间状态。
        gt = read_mask(Path(record.label_path))
        # 逐行说明：计算并保存 seg，作为后续步骤使用的中间状态。
        seg = segmentation_metrics(pred, gt)
        # 逐行说明：计算并保存 pred_components，作为后续步骤使用的中间状态。
        pred_components = filter_components(pred, config=PostprocessConfig())[1]
        # 逐行说明：计算并保存 pred_positive，作为后续步骤使用的中间状态。
        pred_positive = bool(pred_components)
        # 逐行说明：计算并保存 gt_positive，作为后续步骤使用的中间状态。
        gt_positive = bool(sitk.GetArrayViewFromImage(gt).any())
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        class_rows.append(
            # 逐行说明：开始构造多行结构，使配置或参数更清晰。
            {
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "gt_positive": gt_positive,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "pred_positive": pred_positive,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "false_positive_components": len(pred_components) if not gt_positive else 0,
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            }
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        rows.append(
            # 逐行说明：开始构造多行结构，使配置或参数更清晰。
            {
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "case_id": record.case_id,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "dataset": record.dataset,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "split": record.split,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "pred_path": str(pred_path),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "label_path": record.label_path,
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                **seg,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "pred_positive": pred_positive,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "gt_positive": gt_positive,
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            }
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
    # 逐行说明：计算并保存 summary，作为后续步骤使用的中间状态。
    summary = {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "case_count": len(rows),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "classification": classification_metrics(class_rows),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "segmentation": {
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "mean_dice": sum(row["dice"] for row in rows) / len(rows) if rows else 0.0,
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "mean_hd95_mm": sum(row["hd95_mm"] for row in rows if row["hd95_mm"] != float("inf")) / max(1, sum(1 for row in rows if row["hd95_mm"] != float("inf"))),
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        },
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "cases": rows,
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    args.out.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    args.out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    # 逐行说明：计算并保存 csv_path，作为后续步骤使用的中间状态。
    csv_path = args.out.with_suffix(".csv")
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if rows:
        # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
        with csv_path.open("w", encoding="utf-8", newline="") as handle:
            # 逐行说明：计算并保存 writer，作为后续步骤使用的中间状态。
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            writer.writeheader()
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            writer.writerows(rows)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(args.out)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if rows:
        # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
        print(csv_path)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
