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
from skimage import exposure

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.config import PreprocessConfig
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import read_image, write_image


# 逐行说明：定义 resample_image，封装一个可复用的流水线处理步骤。
def resample_image(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    image: sitk.Image,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    target_spacing: tuple[float, float, float],
    # 逐行说明：计算并保存 interpolator: int，作为后续步骤使用的中间状态。
    interpolator: int = sitk.sitkLinear,
    # 逐行说明：计算并保存 default_value: float，作为后续步骤使用的中间状态。
    default_value: float = -1000.0,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> sitk.Image:
    # 逐行说明：计算并保存 original_spacing，作为后续步骤使用的中间状态。
    original_spacing = image.GetSpacing()
    # 逐行说明：计算并保存 original_size，作为后续步骤使用的中间状态。
    original_size = image.GetSize()
    # 逐行说明：计算并保存 target_size，作为后续步骤使用的中间状态。
    target_size = [
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        int(round(original_size[i] * (original_spacing[i] / target_spacing[i])))
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for i in range(3)
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    ]
    # 逐行说明：计算并保存 resampler，作为后续步骤使用的中间状态。
    resampler = sitk.ResampleImageFilter()
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetOutputSpacing(target_spacing)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetSize(target_size)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetOutputDirection(image.GetDirection())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetOutputOrigin(image.GetOrigin())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetTransform(sitk.Transform())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetDefaultPixelValue(default_value)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetInterpolator(interpolator)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return resampler.Execute(image)


# 逐行说明：定义 window_to_unit，封装一个可复用的流水线处理步骤。
def window_to_unit(array: np.ndarray, center: float, width: float) -> np.ndarray:
    # 逐行说明：计算并保存 low，作为后续步骤使用的中间状态。
    low = center - width / 2.0
    # 逐行说明：计算并保存 high，作为后续步骤使用的中间状态。
    high = center + width / 2.0
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return np.clip((array - low) / (high - low), 0.0, 1.0)


# 逐行说明：定义 apply_clahe_3d，封装一个可复用的流水线处理步骤。
def apply_clahe_3d(array: np.ndarray, clip_limit: float, kernel_size: int) -> np.ndarray:
    # 逐行说明：计算并保存 enhanced，作为后续步骤使用的中间状态。
    enhanced = np.empty(array.shape, dtype=np.float32)
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for z in range(array.shape[0]):
        # 逐行说明：计算并保存 enhanced[z]，作为后续步骤使用的中间状态。
        enhanced[z] = exposure.equalize_adapthist(
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            array[z].astype(np.float32),
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            kernel_size=kernel_size,
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            clip_limit=clip_limit,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        ).astype(np.float32)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return enhanced


# 逐行说明：定义 preprocess_ct_image，封装一个可复用的流水线处理步骤。
def preprocess_ct_image(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    image: sitk.Image,
    # 逐行说明：计算并保存 config: PreprocessConfig，作为后续步骤使用的中间状态。
    config: PreprocessConfig = PreprocessConfig(),
    # 逐行说明：计算并保存 apply_clahe: bool，作为后续步骤使用的中间状态。
    apply_clahe: bool = True,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> tuple[sitk.Image, dict[str, object]]:
    # 逐行说明：计算并保存 resampled，作为后续步骤使用的中间状态。
    resampled = resample_image(image, config.target_spacing, sitk.sitkLinear, config.hu_clip[0])
    # 逐行说明：计算并保存 array，作为后续步骤使用的中间状态。
    array = sitk.GetArrayFromImage(resampled).astype(np.float32)
    # 逐行说明：计算并保存 clipped，作为后续步骤使用的中间状态。
    clipped = np.clip(array, config.hu_clip[0], config.hu_clip[1])
    # 逐行说明：计算并保存 windowed，作为后续步骤使用的中间状态。
    windowed = window_to_unit(clipped, config.pe_window_center, config.pe_window_width)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if apply_clahe:
        # 逐行说明：计算并保存 processed，作为后续步骤使用的中间状态。
        processed = apply_clahe_3d(windowed, config.clahe_clip_limit, config.clahe_kernel_size)
    # 逐行说明：处理所有前置条件都未命中时的默认路径。
    else:
        # 逐行说明：计算并保存 processed，作为后续步骤使用的中间状态。
        processed = windowed.astype(np.float32)

    # 逐行说明：计算并保存 out，作为后续步骤使用的中间状态。
    out = sitk.GetImageFromArray(processed.astype(np.float32))
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    out.CopyInformation(resampled)
    # 逐行说明：计算并保存 metadata，作为后续步骤使用的中间状态。
    metadata = {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "original_size": image.GetSize(),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "original_spacing": image.GetSpacing(),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "output_size": out.GetSize(),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "output_spacing": out.GetSpacing(),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "config": asdict(config),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "intensity": "PE window mapped to [0, 1], optional CLAHE",
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return out, metadata


# 逐行说明：定义 preprocess_mask_image，封装一个可复用的流水线处理步骤。
def preprocess_mask_image(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    mask: sitk.Image,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    reference: sitk.Image,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> sitk.Image:
    # 逐行说明：计算并保存 resampler，作为后续步骤使用的中间状态。
    resampler = sitk.ResampleImageFilter()
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetReferenceImage(reference)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetTransform(sitk.Transform())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetDefaultPixelValue(0)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    resampler.SetInterpolator(sitk.sitkNearestNeighbor)
    # 逐行说明：计算并保存 out，作为后续步骤使用的中间状态。
    out = resampler.Execute(mask)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.Cast(out > 0, sitk.sitkUInt8)


# 逐行说明：定义 preprocess_ct_file，封装一个可复用的流水线处理步骤。
def preprocess_ct_file(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    input_path: str | Path,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    output_path: str | Path,
    # 逐行说明：计算并保存 config: PreprocessConfig，作为后续步骤使用的中间状态。
    config: PreprocessConfig = PreprocessConfig(),
    # 逐行说明：计算并保存 apply_clahe: bool，作为后续步骤使用的中间状态。
    apply_clahe: bool = True,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> tuple[Path, dict[str, object]]:
    # 逐行说明：计算并保存 image，作为后续步骤使用的中间状态。
    image = read_image(input_path)
    # 逐行说明：计算并保存 processed, metadata，作为后续步骤使用的中间状态。
    processed, metadata = preprocess_ct_image(image, config, apply_clahe=apply_clahe)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return write_image(processed, output_path), metadata
