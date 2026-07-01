# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from typing import Any


# 逐行说明：定义 build_report，封装一个可复用的流水线处理步骤。
def build_report(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    case_id: str,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    summary: dict[str, Any],
    # 逐行说明：计算并保存 image_path: str，作为后续步骤使用的中间状态。
    image_path: str = "",
    # 逐行说明：计算并保存 mask_path: str，作为后续步骤使用的中间状态。
    mask_path: str = "",
    # 逐行说明：计算并保存 model_name: str，作为后续步骤使用的中间状态。
    model_name: str = "",
    # 逐行说明：计算并保存 warnings: list[str] | None，作为后续步骤使用的中间状态。
    warnings: list[str] | None = None,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> dict[str, Any]:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "case_id": case_id,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "image_path": image_path,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "mask_path": mask_path,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "model_name": model_name,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "result": {
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "pe_positive": bool(summary.get("pe_positive", False)),
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "component_count": int(summary.get("component_count", 0)),
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "components": summary.get("components", []),
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "quantitative": summary.get("quantitative", {}),
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        },
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "quality_control": {
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "warnings": warnings or [],
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "requires_radiologist_review": True,
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        },
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "disclaimer": "Research prototype output. Not for clinical diagnosis without expert review.",
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }


# 逐行说明：定义 write_json_report，封装一个可复用的流水线处理步骤。
def write_json_report(report: dict[str, Any], path: str | Path) -> Path:
    # 逐行说明：计算并保存 path，作为后续步骤使用的中间状态。
    path = Path(path)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with path.open("w", encoding="utf-8") as handle:
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        json.dump(report, handle, ensure_ascii=False, indent=2)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return path


# 逐行说明：定义 write_text_report，封装一个可复用的流水线处理步骤。
def write_text_report(report: dict[str, Any], path: str | Path) -> Path:
    # 逐行说明：计算并保存 result，作为后续步骤使用的中间状态。
    result = report["result"]
    # 逐行说明：计算并保存 quant，作为后续步骤使用的中间状态。
    quant = result.get("quantitative", {})
    # 逐行说明：计算并保存 lines，作为后续步骤使用的中间状态。
    lines = [
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        f"Case ID: {report['case_id']}",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        f"PE positive: {result['pe_positive']}",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        f"Component count: {result['component_count']}",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        f"Lesion volume (mm3): {quant.get('lesion_volume_mm3', 0):.2f}",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        f"PAOI (%): {quant.get('paoi_percent', 0):.2f}",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "Components:",
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    ]
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for item in result.get("components", []):
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        lines.append(
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            f"- #{item['component_id']}: {item['volume_mm3']:.2f} mm3, "
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            f"centroid={item['centroid_xyz_mm']}"
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    lines.extend(["", report["disclaimer"]])
    # 逐行说明：计算并保存 path，作为后续步骤使用的中间状态。
    path = Path(path)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    path.write_text("\n".join(lines), encoding="utf-8")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return path
