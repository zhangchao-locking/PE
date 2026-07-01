# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import csv
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from dataclasses import dataclass, field
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from datetime import datetime, timezone
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from typing import Any


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass
# 逐行说明：定义 PreprocessLogRow 业务数据结构，供整条处理流水线使用。
class PreprocessLogRow:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    case_id: str
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    dataset: str
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    status: str
    # 逐行说明：计算并保存 message: str，作为后续步骤使用的中间状态。
    message: str = ""
    # 逐行说明：计算并保存 timestamp: str，作为后续步骤使用的中间状态。
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# 逐行说明：定义 LOG_FIELDS，作为后续步骤使用的中间状态。
LOG_FIELDS = ("timestamp", "case_id", "dataset", "status", "message")


# 逐行说明：定义 append_preprocess_log，封装一个可复用的流水线处理步骤。
def append_preprocess_log(log_path: Path, row: PreprocessLogRow) -> None:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    log_path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：计算并保存 write_header，作为后续步骤使用的中间状态。
    write_header = not log_path.exists() or log_path.stat().st_size == 0
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with log_path.open("a", encoding="utf-8", newline="") as handle:
        # 逐行说明：计算并保存 writer，作为后续步骤使用的中间状态。
        writer = csv.DictWriter(handle, fieldnames=LOG_FIELDS)
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if write_header:
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            writer.writeheader()
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        writer.writerow(
            {
                "timestamp": row.timestamp,
                "case_id": row.case_id,
                "dataset": row.dataset,
                "status": row.status,
                "message": row.message,
            }
        )


# 逐行说明：定义 write_case_metadata，封装一个可复用的流水线处理步骤。
def write_case_metadata(metadata_path: Path, payload: dict[str, Any]) -> Path:
    # 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
    import json

    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    metadata_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return metadata_path


# 逐行说明：定义 output_is_complete，封装一个可复用的流水线处理步骤。
def output_is_complete(image_path: Path, metadata_path: Path, min_image_bytes: int = 1024) -> bool:
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not image_path.exists() or image_path.stat().st_size < min_image_bytes:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return False
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not metadata_path.exists() or metadata_path.stat().st_size == 0:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return False
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return True