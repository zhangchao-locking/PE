# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import read_image, write_image


# 逐行说明：定义 segmentation_parts_for_case，封装一个可复用的流水线处理步骤。
def segmentation_parts_for_case(parts_root: Path, case_id: str) -> list[Path]:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sorted((parts_root / case_id).glob(f"{case_id}_part_*.nii.gz"))


# 逐行说明：定义 merge_segmentation_parts，封装一个可复用的流水线处理步骤。
def merge_segmentation_parts(parts: list[Path], reference_image: sitk.Image | None = None) -> sitk.Image:
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not parts:
        # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
        raise FileNotFoundError("No segmentation part files were provided.")
    # 逐行说明：计算并保存 merged: sitk.Image | None，作为后续步骤使用的中间状态。
    merged: sitk.Image | None = None
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for part in parts:
        # 逐行说明：计算并保存 mask，作为后续步骤使用的中间状态。
        mask = sitk.Cast(read_image(part) > 0, sitk.sitkUInt8)
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if reference_image is not None:
            # 逐行说明：计算并保存 resampler，作为后续步骤使用的中间状态。
            resampler = sitk.ResampleImageFilter()
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            resampler.SetReferenceImage(reference_image)
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            resampler.SetTransform(sitk.Transform())
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            resampler.SetDefaultPixelValue(0)
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            resampler.SetInterpolator(sitk.sitkNearestNeighbor)
            # 逐行说明：计算并保存 mask，作为后续步骤使用的中间状态。
            mask = sitk.Cast(resampler.Execute(mask) > 0, sitk.sitkUInt8)
        # 逐行说明：计算并保存 merged，作为后续步骤使用的中间状态。
        merged = mask if merged is None else sitk.Or(merged, mask)
    # 逐行说明：校验流程继续前必须成立的关键不变量。
    assert merged is not None
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(merged > 0, sitk.sitkUInt8)


# 逐行说明：定义 merge_case，封装一个可复用的流水线处理步骤。
def merge_case(parts_root: Path, image_path: Path, output_path: Path) -> Path:
    # 逐行说明：计算并保存 case_id，作为后续步骤使用的中间状态。
    case_id = image_path.name.replace("_0000.nii.gz", "")
    # 逐行说明：计算并保存 parts，作为后续步骤使用的中间状态。
    parts = segmentation_parts_for_case(parts_root, case_id)
    # 逐行说明：计算并保存 reference，作为后续步骤使用的中间状态。
    reference = read_image(image_path)
    # 逐行说明：计算并保存 merged，作为后续步骤使用的中间状态。
    merged = merge_segmentation_parts(parts, reference)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return write_image(merged, output_path)
