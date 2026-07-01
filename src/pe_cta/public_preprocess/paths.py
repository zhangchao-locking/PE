# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from dataclasses import dataclass
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pe_cta.config import PROJECT_ROOT


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass(frozen=True)
# 逐行说明：定义 PublicProcessedLayout 业务数据结构，供整条处理流水线使用。
class PublicProcessedLayout:
    # 逐行说明：计算并保存 root: Path，作为后续步骤使用的中间状态。
    root: Path = PROJECT_ROOT / "data" / "processed"
    # 逐行说明：计算并保存 reports_preprocess: Path，作为后续步骤使用的中间状态。
    reports_preprocess: Path = PROJECT_ROOT / "reports" / "preprocess"
    # 逐行说明：计算并保存 manifests: Path，作为后续步骤使用的中间状态。
    manifests: Path = PROJECT_ROOT / "data" / "manifests"

    # 逐行说明：定义 cad_pe，封装一个可复用的流水线处理步骤。
    @property
    def cad_pe(self) -> Path:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return self.root / "cad_pe"

    # 逐行说明：定义 read，封装一个可复用的流水线处理步骤。
    @property
    def read(self) -> Path:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return self.root / "read"

    # 逐行说明：定义 fumpe，封装一个可复用的流水线处理步骤。
    @property
    def fumpe(self) -> Path:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return self.root / "fumpe"

    # 逐行说明：定义 dataset_dirs，封装一个可复用的流水线处理步骤。
    def dataset_dirs(self, dataset: str) -> dict[str, Path]:
        # 逐行说明：计算并保存 base，作为后续步骤使用的中间状态。
        base = self.root / dataset
        # 逐行说明：计算并保存 common，作为后续步骤使用的中间状态。
        common = {
            "images": base / "images",
            "labels_candidate": base / "labels_candidate",
            "metadata": base / "metadata",
        }
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if dataset in ("read", "fumpe"):
            # 逐行说明：计算并保存 common["extracted"]，作为后续步骤使用的中间状态。
            common["extracted"] = base / "extracted"
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return common


# 逐行说明：定义 ensure_public_processed_dirs，封装一个可复用的流水线处理步骤。
def ensure_public_processed_dirs(layout: PublicProcessedLayout | None = None) -> PublicProcessedLayout:
    # 逐行说明：计算并保存 layout，作为后续步骤使用的中间状态。
    layout = layout or PublicProcessedLayout()
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for dataset in ("cad_pe", "read", "fumpe"):
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for path in layout.dataset_dirs(dataset).values():
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            path.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    layout.reports_preprocess.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    layout.manifests.mkdir(parents=True, exist_ok=True)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return layout