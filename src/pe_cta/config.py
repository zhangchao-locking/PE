# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from dataclasses import dataclass
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from typing import Any


# 逐行说明：计算并保存 PROJECT_ROOT，作为后续步骤使用的中间状态。
PROJECT_ROOT = Path(__file__).resolve().parents[2]


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass(frozen=True)
# 逐行说明：定义 ProjectPaths 业务数据结构，供整条处理流水线使用。
class ProjectPaths:
    # 逐行说明：计算并保存 root: Path，作为后续步骤使用的中间状态。
    root: Path = PROJECT_ROOT
    # 逐行说明：计算并保存 raw_dir: Path，作为后续步骤使用的中间状态。
    raw_dir: Path = PROJECT_ROOT / "data" / "raw"
    # 逐行说明：计算并保存 processed_dir: Path，作为后续步骤使用的中间状态。
    processed_dir: Path = PROJECT_ROOT / "data" / "processed"
    # 逐行说明：计算并保存 labels_dir: Path，作为后续步骤使用的中间状态。
    labels_dir: Path = PROJECT_ROOT / "data" / "labels"
    # 逐行说明：计算并保存 manifests_dir: Path，作为后续步骤使用的中间状态。
    manifests_dir: Path = PROJECT_ROOT / "data" / "manifests"
    # 逐行说明：计算并保存 nnunet_dir: Path，作为后续步骤使用的中间状态。
    nnunet_dir: Path = PROJECT_ROOT / "data" / "nnunet"
    # 逐行说明：计算并保存 reports_dir: Path，作为后续步骤使用的中间状态。
    reports_dir: Path = PROJECT_ROOT / "reports"
    # 逐行说明：计算并保存 models_dir: Path，作为后续步骤使用的中间状态。
    models_dir: Path = PROJECT_ROOT / "models"


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass(frozen=True)
# 逐行说明：定义 PreprocessConfig 业务数据结构，供整条处理流水线使用。
class PreprocessConfig:
    # 逐行说明：计算并保存 target_spacing: tuple[float, float, float]，作为后续步骤使用的中间状态。
    target_spacing: tuple[float, float, float] = (1.0, 1.0, 1.0)
    # 逐行说明：计算并保存 hu_clip: tuple[float, float]，作为后续步骤使用的中间状态。
    hu_clip: tuple[float, float] = (-1000.0, 1000.0)
    # 逐行说明：计算并保存 pe_window_center: float，作为后续步骤使用的中间状态。
    pe_window_center: float = 100.0
    # 逐行说明：计算并保存 pe_window_width: float，作为后续步骤使用的中间状态。
    pe_window_width: float = 700.0
    # 逐行说明：计算并保存 clahe_clip_limit: float，作为后续步骤使用的中间状态。
    clahe_clip_limit: float = 0.01
    # 逐行说明：计算并保存 clahe_kernel_size: int，作为后续步骤使用的中间状态。
    clahe_kernel_size: int = 64
    # 逐行说明：计算并保存 output_pixel_type: str，作为后续步骤使用的中间状态。
    output_pixel_type: str = "float32"


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass(frozen=True)
# 逐行说明：定义 PostprocessConfig 业务数据结构，供整条处理流水线使用。
class PostprocessConfig:
    # 逐行说明：计算并保存 probability_threshold: float，作为后续步骤使用的中间状态。
    probability_threshold: float = 0.5
    # 逐行说明：计算并保存 min_component_voxels: int，作为后续步骤使用的中间状态。
    min_component_voxels: int = 8
    # 逐行说明：计算并保存 min_component_volume_mm3: float，作为后续步骤使用的中间状态。
    min_component_volume_mm3: float = 2.0
    # 逐行说明：计算并保存 vessel_dilation_mm: float，作为后续步骤使用的中间状态。
    vessel_dilation_mm: float = 2.0


# 逐行说明：定义 load_yaml，封装一个可复用的流水线处理步骤。
def load_yaml(path: Path) -> dict[str, Any]:
    # 逐行说明：进入受保护代码块，便于清晰报告依赖或数据异常。
    try:
        # 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
        import yaml
    # 逐行说明：处理匹配到的异常分支，并给出可控的错误响应。
    except ImportError as exc:
        # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
        raise RuntimeError("Install pyyaml to load YAML configuration files.") from exc
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with Path(path).open("r", encoding="utf-8") as handle:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return yaml.safe_load(handle) or {}


# 逐行说明：定义 ensure_dirs，封装一个可复用的流水线处理步骤。
def ensure_dirs(paths: ProjectPaths = ProjectPaths()) -> None:
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for value in paths.__dict__.values():
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if isinstance(value, Path):
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            value.mkdir(parents=True, exist_ok=True)
