# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk


# 逐行说明：定义 read_image，封装一个可复用的流水线处理步骤。
def read_image(path: str | Path) -> sitk.Image:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.ReadImage(str(path))


# 逐行说明：定义 write_image，封装一个可复用的流水线处理步骤。
def write_image(image: sitk.Image, path: str | Path, compress: bool = True) -> Path:
    # 逐行说明：计算并保存 path，作为后续步骤使用的中间状态。
    path = Path(path)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    sitk.WriteImage(image, str(path), useCompression=compress)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return path


# 逐行说明：定义 copy_geometry，封装一个可复用的流水线处理步骤。
def copy_geometry(source: sitk.Image, target: sitk.Image) -> sitk.Image:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    target.SetOrigin(source.GetOrigin())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    target.SetDirection(source.GetDirection())
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    target.SetSpacing(source.GetSpacing())
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return target


# 逐行说明：定义 discover_dicom_series，封装一个可复用的流水线处理步骤。
def discover_dicom_series(input_dir: str | Path) -> list[tuple[str, list[str]]]:
    # 逐行说明：计算并保存 input_dir，作为后续步骤使用的中间状态。
    input_dir = Path(input_dir)
    # 逐行说明：计算并保存 reader，作为后续步骤使用的中间状态。
    reader = sitk.ImageSeriesReader()
    # 逐行说明：计算并保存 series_ids，作为后续步骤使用的中间状态。
    series_ids = reader.GetGDCMSeriesIDs(str(input_dir)) or []
    # 逐行说明：计算并保存 series，作为后续步骤使用的中间状态。
    series = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for series_id in series_ids:
        # 逐行说明：计算并保存 names，作为后续步骤使用的中间状态。
        names = reader.GetGDCMSeriesFileNames(str(input_dir), series_id)
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if names:
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            series.append((series_id, list(names)))
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return series


# 逐行说明：定义 dicom_series_to_nifti，封装一个可复用的流水线处理步骤。
def dicom_series_to_nifti(
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    input_dir: str | Path,
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    output_dir: str | Path,
    # 逐行说明：计算并保存 series_id: str | None，作为后续步骤使用的中间状态。
    series_id: str | None = None,
    # 逐行说明：计算并保存 output_name: str | None，作为后续步骤使用的中间状态。
    output_name: str | None = None,
# 逐行说明：开启新的作用域代码块，控制后续缩进语句的执行范围。
) -> list[Path]:
    # 逐行说明：计算并保存 output_dir，作为后续步骤使用的中间状态。
    output_dir = Path(output_dir)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    output_dir.mkdir(parents=True, exist_ok=True)
    # 逐行说明：计算并保存 series，作为后续步骤使用的中间状态。
    series = discover_dicom_series(input_dir)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not series:
        # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
        raise FileNotFoundError(f"No DICOM series found under {input_dir}")
    # 逐行说明：计算并保存 selected，作为后续步骤使用的中间状态。
    selected = [item for item in series if series_id is None or item[0] == series_id]
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not selected:
        # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
        raise ValueError(f"Series {series_id!r} was not found under {input_dir}")

    # 逐行说明：计算并保存 outputs: list[Path]，作为后续步骤使用的中间状态。
    outputs: list[Path] = []
    # 逐行说明：计算并保存 reader，作为后续步骤使用的中间状态。
    reader = sitk.ImageSeriesReader()
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for index, (sid, file_names) in enumerate(selected, start=1):
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        reader.SetFileNames(file_names)
        # 逐行说明：计算并保存 image，作为后续步骤使用的中间状态。
        image = reader.Execute()
        # 逐行说明：计算并保存 safe_id，作为后续步骤使用的中间状态。
        safe_id = sid.replace(".", "_")
        # 逐行说明：计算并保存 name，作为后续步骤使用的中间状态。
        name = output_name if output_name and len(selected) == 1 else f"series_{index}_{safe_id}.nii.gz"
        # 逐行说明：计算并保存 out_path，作为后续步骤使用的中间状态。
        out_path = output_dir / name
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        write_image(image, out_path)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        outputs.append(out_path)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return outputs


# 逐行说明：定义 image_spacing_zyx，封装一个可复用的流水线处理步骤。
def image_spacing_zyx(image: sitk.Image) -> tuple[float, float, float]:
    # 逐行说明：计算并保存 spacing_xyz，作为后续步骤使用的中间状态。
    spacing_xyz = image.GetSpacing()
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return spacing_xyz[2], spacing_xyz[1], spacing_xyz[0]


# 逐行说明：定义 voxel_volume_mm3，封装一个可复用的流水线处理步骤。
def voxel_volume_mm3(image: sitk.Image) -> float:
    # 逐行说明：计算并保存 spacing，作为后续步骤使用的中间状态。
    spacing = image.GetSpacing()
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return float(spacing[0] * spacing[1] * spacing[2])
