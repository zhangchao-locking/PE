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
from pe_cta.config import PostprocessConfig
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.inference import load_prediction_or_run, save_prediction
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import read_image
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.postprocess import postprocess_prediction
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.reporting import build_report, write_json_report, write_text_report


# 逐行说明：定义 case_id_from_path，封装一个可复用的流水线处理步骤。
def case_id_from_path(path: Path) -> str:
    # 逐行说明：计算并保存 name，作为后续步骤使用的中间状态。
    name = path.name
    # 逐行说明：计算并保存 stem，作为后续步骤使用的中间状态。
    stem = name[:-7] if name.endswith(".nii.gz") else path.stem
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return stem[:-5] if stem.endswith("_0000") else stem


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser(description="PE inference/reporting prototype.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--input", required=True, type=Path, help="Preprocessed or raw NIfTI volume.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--model", type=Path, default=None, help="Optional ONNX model.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--prediction", type=Path, default=None, help="Optional existing probability/mask NIfTI.")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--vessel-mask", type=Path, default=None)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--output-dir", type=Path, default=Path("reports"))
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--threshold", type=float, default=0.5)
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：计算并保存 case_id，作为后续步骤使用的中间状态。
    case_id = case_id_from_path(args.input)
    # 逐行说明：计算并保存 probability_or_mask, is_probability, warnings, model_name，作为后续步骤使用的中间状态。
    probability_or_mask, is_probability, warnings, model_name = load_prediction_or_run(args.input, args.prediction, args.model)
    # 逐行说明：计算并保存 vessel，作为后续步骤使用的中间状态。
    vessel = read_image(args.vessel_mask) if args.vessel_mask else None
    # 逐行说明：计算并保存 config，作为后续步骤使用的中间状态。
    config = PostprocessConfig(probability_threshold=args.threshold)
    # 逐行说明：计算并保存 mask, summary，作为后续步骤使用的中间状态。
    mask, summary = postprocess_prediction(probability_or_mask, vessel, config=config, is_probability=is_probability)

    # 逐行说明：计算并保存 mask_path，作为后续步骤使用的中间状态。
    mask_path = args.output_dir / f"{case_id}_pe_mask.nii.gz"
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    save_prediction(mask, mask_path)
    # 逐行说明：计算并保存 report，作为后续步骤使用的中间状态。
    report = build_report(
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        case_id=case_id,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        summary=summary,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        image_path=str(args.input),
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        mask_path=str(mask_path),
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        model_name=model_name,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        warnings=warnings,
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    )
    # 逐行说明：计算并保存 json_path，作为后续步骤使用的中间状态。
    json_path = write_json_report(report, args.output_dir / f"{case_id}_report.json")
    # 逐行说明：计算并保存 text_path，作为后续步骤使用的中间状态。
    text_path = write_text_report(report, args.output_dir / f"{case_id}_report.txt")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(json_path)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(text_path)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(mask_path)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
    raise SystemExit(main())
