# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from dataclasses import asdict
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import numpy as np
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.config import PostprocessConfig
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import read_image, voxel_volume_mm3, write_image


# 逐行说明：定义 binary_from_probability，封装一个可复用的流水线处理步骤。
def binary_from_probability(probability: sitk.Image, threshold: float) -> sitk.Image:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(probability >= threshold, sitk.sitkUInt8)


# 逐行说明：定义 apply_vessel_constraint，封装一个可复用的流水线处理步骤。
def apply_vessel_constraint(mask: sitk.Image, vessel_mask: sitk.Image, dilation_mm: float) -> sitk.Image:
    # 逐行说明：计算并保存 spacing，作为后续步骤使用的中间状态。
    spacing = vessel_mask.GetSpacing()
    # 逐行说明：计算并保存 radius，作为后续步骤使用的中间状态。
    radius = [max(1, int(round(dilation_mm / axis_spacing))) for axis_spacing in spacing]
    # 逐行说明：计算并保存 dilated，作为后续步骤使用的中间状态。
    dilated = sitk.BinaryDilate(sitk.Cast(vessel_mask > 0, sitk.sitkUInt8), radius)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(sitk.And(mask > 0, dilated > 0), sitk.sitkUInt8)


# 逐行说明：定义 filter_components，封装一个可复用的流水线处理步骤。
def filter_components(mask: sitk.Image, config: PostprocessConfig) -> tuple[sitk.Image, list[dict[str, object]]]:
    # 逐行说明：计算并保存 connected，作为后续步骤使用的中间状态。
    connected = sitk.ConnectedComponent(sitk.Cast(mask > 0, sitk.sitkUInt8))
    # 逐行说明：计算并保存 stats，作为后续步骤使用的中间状态。
    stats = sitk.LabelShapeStatisticsImageFilter()
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    stats.Execute(connected)
    # 逐行说明：计算并保存 voxel_volume，作为后续步骤使用的中间状态。
    voxel_volume = voxel_volume_mm3(mask)
    # 逐行说明：计算并保存 keep_labels: list[int]，作为后续步骤使用的中间状态。
    keep_labels: list[int] = []
    # 逐行说明：计算并保存 components: list[dict[str, object]]，作为后续步骤使用的中间状态。
    components: list[dict[str, object]] = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for label in stats.GetLabels():
        # 逐行说明：计算并保存 voxels，作为后续步骤使用的中间状态。
        voxels = int(stats.GetNumberOfPixels(label))
        # 逐行说明：计算并保存 volume，作为后续步骤使用的中间状态。
        volume = voxels * voxel_volume
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if voxels < config.min_component_voxels or volume < config.min_component_volume_mm3:
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        keep_labels.append(label)
        # 逐行说明：计算并保存 bbox，作为后续步骤使用的中间状态。
        bbox = stats.GetBoundingBox(label)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        components.append(
            # 逐行说明：开始构造多行结构，使配置或参数更清晰。
            {
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "component_id": int(label),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "voxel_count": voxels,
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "volume_mm3": float(volume),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "centroid_xyz_mm": tuple(float(x) for x in stats.GetCentroid(label)),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "bbox_index_xyz_size_xyz": tuple(int(x) for x in bbox),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "max_diameter_mm": float(stats.GetEquivalentSphericalRadius(label) * 2.0),
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            }
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not keep_labels:
        # 逐行说明：计算并保存 empty，作为后续步骤使用的中间状态。
        empty = sitk.Image(mask.GetSize(), sitk.sitkUInt8)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        empty.CopyInformation(mask)
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return empty, []
    # 逐行说明：计算并保存 keep，作为后续步骤使用的中间状态。
    keep = sitk.BinaryThreshold(connected, keep_labels[0], keep_labels[0], 1, 0)
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for label in keep_labels[1:]:
        # 逐行说明：计算并保存 keep，作为后续步骤使用的中间状态。
        keep = sitk.Or(keep, sitk.BinaryThreshold(connected, label, label, 1, 0))
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    keep.CopyInformation(mask)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(keep, sitk.sitkUInt8), components


# 逐行说明：定义 compute_paoi，封装一个可复用的流水线处理步骤。
def compute_paoi(mask: sitk.Image, vessel_mask: sitk.Image | None = None) -> dict[str, float]:
    # 逐行说明：计算并保存 lesion_voxels，作为后续步骤使用的中间状态。
    lesion_voxels = int(np.count_nonzero(sitk.GetArrayViewFromImage(mask)))
    # 逐行说明：计算并保存 lesion_volume，作为后续步骤使用的中间状态。
    lesion_volume = lesion_voxels * voxel_volume_mm3(mask)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if vessel_mask is None:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return {
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "lesion_volume_mm3": float(lesion_volume),
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "paoi_percent": 0.0,
            # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
            "paoi_denominator": 0.0,
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        }
    # 逐行说明：计算并保存 vessel_voxels，作为后续步骤使用的中间状态。
    vessel_voxels = int(np.count_nonzero(sitk.GetArrayViewFromImage(vessel_mask)))
    # 逐行说明：计算并保存 vessel_volume，作为后续步骤使用的中间状态。
    vessel_volume = vessel_voxels * voxel_volume_mm3(vessel_mask)
    # 逐行说明：计算并保存 paoi，作为后续步骤使用的中间状态。
    paoi = 100.0 * lesion_volume / vessel_volume if vessel_volume > 0 else 0.0
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "lesion_volume_mm3": float(lesion_volume),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "paoi_percent": float(paoi),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "paoi_denominator": float(vessel_volume),
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }


# 逐行说明：定义 postprocess_prediction，封装一个可复用的流水线处理步骤。
def postprocess_prediction(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    probability_or_mask: sitk.Image,
    # 逐行说明：计算并保存 vessel_mask: sitk.Image | None，作为后续步骤使用的中间状态。
    vessel_mask: sitk.Image | None = None,
    # 逐行说明：计算并保存 config: PostprocessConfig，作为后续步骤使用的中间状态。
    config: PostprocessConfig = PostprocessConfig(),
    # 逐行说明：计算并保存 is_probability: bool，作为后续步骤使用的中间状态。
    is_probability: bool = True,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> tuple[sitk.Image, dict[str, object]]:
    # 逐行说明：计算并保存 mask，作为后续步骤使用的中间状态。
    mask = binary_from_probability(probability_or_mask, config.probability_threshold) if is_probability else sitk.Cast(probability_or_mask > 0, sitk.sitkUInt8)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if vessel_mask is not None:
        # 逐行说明：计算并保存 mask，作为后续步骤使用的中间状态。
        mask = apply_vessel_constraint(mask, vessel_mask, config.vessel_dilation_mm)
    # 逐行说明：计算并保存 filtered, components，作为后续步骤使用的中间状态。
    filtered, components = filter_components(mask, config)
    # 逐行说明：计算并保存 quantitative，作为后续步骤使用的中间状态。
    quantitative = compute_paoi(filtered, vessel_mask)
    # 逐行说明：计算并保存 summary，作为后续步骤使用的中间状态。
    summary = {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "pe_positive": bool(components),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "component_count": len(components),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "components": components,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "quantitative": quantitative,
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "postprocess_config": asdict(config),
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return filtered, summary


# 逐行说明：定义 postprocess_file，封装一个可复用的流水线处理步骤。
def postprocess_file(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    input_path: str | Path,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    output_path: str | Path,
    # 逐行说明：计算并保存 vessel_mask_path: str | Path | None，作为后续步骤使用的中间状态。
    vessel_mask_path: str | Path | None = None,
    # 逐行说明：计算并保存 config: PostprocessConfig，作为后续步骤使用的中间状态。
    config: PostprocessConfig = PostprocessConfig(),
    # 逐行说明：计算并保存 is_probability: bool，作为后续步骤使用的中间状态。
    is_probability: bool = True,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> tuple[Path, dict[str, object]]:
    # 逐行说明：计算并保存 image，作为后续步骤使用的中间状态。
    image = read_image(input_path)
    # 逐行说明：计算并保存 vessel，作为后续步骤使用的中间状态。
    vessel = read_image(vessel_mask_path) if vessel_mask_path else None
    # 逐行说明：计算并保存 mask, summary，作为后续步骤使用的中间状态。
    mask, summary = postprocess_prediction(image, vessel, config, is_probability=is_probability)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return write_image(mask, output_path), summary
