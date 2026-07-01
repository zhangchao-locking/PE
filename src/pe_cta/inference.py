# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import numpy as np
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.io import read_image, write_image


# 逐行说明：定义 empty_prediction_like，封装一个可复用的流水线处理步骤。
def empty_prediction_like(image: sitk.Image) -> sitk.Image:
    # 逐行说明：计算并保存 out，作为后续步骤使用的中间状态。
    out = sitk.Image(image.GetSize(), sitk.sitkUInt8)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    out.CopyInformation(image)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return out


# 逐行说明：定义 run_onnx_sliding_stub，封装一个可复用的流水线处理步骤。
def run_onnx_sliding_stub(image: sitk.Image, model_path: str | Path) -> sitk.Image:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    """Minimal ONNX volume entry point.

    This expects a model that accepts one full volume tensor shaped [1, 1, Z, Y, X]
    and returns a same-size probability map. Production deployment should replace
    this with tiled inference matching the trained nnU-Net export plan.
    """
    # 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
    import onnxruntime as ort

    # 逐行说明：计算并保存 array，作为后续步骤使用的中间状态。
    array = sitk.GetArrayFromImage(image).astype(np.float32)[None, None]
    # 逐行说明：计算并保存 session，作为后续步骤使用的中间状态。
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    # 逐行说明：计算并保存 input_name，作为后续步骤使用的中间状态。
    input_name = session.get_inputs()[0].name
    # 逐行说明：计算并保存 output，作为后续步骤使用的中间状态。
    output = session.run(None, {input_name: array})[0]
    # 逐行说明：计算并保存 probability，作为后续步骤使用的中间状态。
    probability = np.squeeze(output).astype(np.float32)
    # 逐行说明：计算并保存 out，作为后续步骤使用的中间状态。
    out = sitk.GetImageFromArray(probability)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    out.CopyInformation(image)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return out


# 逐行说明：定义 load_prediction_or_run，封装一个可复用的流水线处理步骤。
def load_prediction_or_run(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    image_path: str | Path,
    # 逐行说明：计算并保存 prediction_path: str | Path | None，作为后续步骤使用的中间状态。
    prediction_path: str | Path | None = None,
    # 逐行说明：计算并保存 model_path: str | Path | None，作为后续步骤使用的中间状态。
    model_path: str | Path | None = None,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> tuple[sitk.Image, bool, list[str], str]:
    # 逐行说明：计算并保存 image，作为后续步骤使用的中间状态。
    image = read_image(image_path)
    # 逐行说明：计算并保存 warnings: list[str]，作为后续步骤使用的中间状态。
    warnings: list[str] = []
    # 逐行说明：计算并保存 model_name，作为后续步骤使用的中间状态。
    model_name = ""
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if prediction_path:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return read_image(prediction_path), False, warnings, "external_prediction"
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if model_path:
        # 逐行说明：计算并保存 model_name，作为后续步骤使用的中间状态。
        model_name = Path(model_path).name
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return run_onnx_sliding_stub(image, model_path), True, warnings, model_name
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    warnings.append("No model or prediction was provided; generated an empty research-prototype output.")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return empty_prediction_like(image), False, warnings, "no_model"


# 逐行说明：定义 save_prediction，封装一个可复用的流水线处理步骤。
def save_prediction(prediction: sitk.Image, path: str | Path) -> Path:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return write_image(prediction, path)
