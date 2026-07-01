# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from dataclasses import asdict, dataclass
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import csv
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path


# 逐行说明：自动生成数据容器的常用方法，同时保留字段结构的显式定义。
@dataclass
# 逐行说明：定义 CaseRecord 业务数据结构，供整条处理流水线使用。
class CaseRecord:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    case_id: str
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    dataset: str
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    split: str
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    image_path: str
    # 逐行说明：计算并保存 label_path: str，作为后续步骤使用的中间状态。
    label_path: str = ""
    # 逐行说明：计算并保存 vessel_mask_path: str，作为后续步骤使用的中间状态。
    vessel_mask_path: str = ""
    # 逐行说明：计算并保存 source: str，作为后续步骤使用的中间状态。
    source: str = ""
    # 逐行说明：计算并保存 status: str，作为后续步骤使用的中间状态。
    status: str = "available"
    # 逐行说明：计算并保存 notes: str，作为后续步骤使用的中间状态。
    notes: str = ""


# 逐行说明：定义 strip_nii_suffix，封装一个可复用的流水线处理步骤。
def strip_nii_suffix(path: Path) -> str:
    # 逐行说明：计算并保存 name，作为后续步骤使用的中间状态。
    name = path.name
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for suffix in (".nii.gz", ".nii"):
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if name.endswith(suffix):
            # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
            return name[: -len(suffix)]
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return path.stem


# 逐行说明：定义 file_is_complete，封装一个可复用的流水线处理步骤。
def file_is_complete(path: Path, expected_size: int | None = None) -> bool:
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not path.exists() or path.stat().st_size == 0:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return False
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return expected_size is None or expected_size <= 0 or path.stat().st_size == expected_size


# 逐行说明：定义 scan_cad_pe，封装一个可复用的流水线处理步骤。
def scan_cad_pe(raw_dir: Path) -> list[CaseRecord]:
    # 逐行说明：计算并保存 base，作为后续步骤使用的中间状态。
    base = raw_dir / "CAD_PE_CADS" / "0012_cad_pe"
    # 逐行说明：计算并保存 image_dir，作为后续步骤使用的中间状态。
    image_dir = base / "images"
    # 逐行说明：计算并保存 seg_dir，作为后续步骤使用的中间状态。
    seg_dir = base / "segmentations"
    # 逐行说明：计算并保存 verified_dir，作为后续步骤使用的中间状态。
    verified_dir = base / "labels_verified"
    # 逐行说明：计算并保存 candidate_dir，作为后续步骤使用的中间状态。
    candidate_dir = base / "labels_candidate"
    # 逐行说明：计算并保存 records: list[CaseRecord]，作为后续步骤使用的中间状态。
    records: list[CaseRecord] = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for image_path in sorted(image_dir.glob("cad_pe_*_0000.nii.gz")):
        # 逐行说明：计算并保存 case_id，作为后续步骤使用的中间状态。
        case_id = strip_nii_suffix(image_path).replace("_0000", "")
        # 逐行说明：计算并保存 verified_label，作为后续步骤使用的中间状态。
        verified_label = verified_dir / f"{case_id}.nii.gz"
        # 逐行说明：计算并保存 candidate_label，作为后续步骤使用的中间状态。
        candidate_label = candidate_dir / f"{case_id}.nii.gz"
        # 逐行说明：计算并保存 parts_dir，作为后续步骤使用的中间状态。
        parts_dir = seg_dir / case_id
        # 逐行说明：计算并保存 label_path，作为后续步骤使用的中间状态。
        label_path = ""
        # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
        status = "available"
        # 逐行说明：计算并保存 notes，作为后续步骤使用的中间状态。
        notes = ""
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if not file_is_complete(image_path):
            # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
            status = "incomplete"
            # 逐行说明：计算并保存 notes，作为后续步骤使用的中间状态。
            notes = "Image file is missing or empty."
        # 逐行说明：在前置条件未命中时，继续检查下一类业务状态。
        elif verified_label.exists():
            # 逐行说明：计算并保存 label_path，作为后续步骤使用的中间状态。
            label_path = str(verified_label)
            # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
            status = "available"
        # 逐行说明：在前置条件未命中时，继续检查下一类业务状态。
        elif candidate_label.exists():
            # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
            status = "candidate_label_unverified"
            # 逐行说明：计算并保存 notes，作为后续步骤使用的中间状态。
            notes = "Candidate mask exists; verify PE semantics and copy to labels_verified before training."
        # 逐行说明：在前置条件未命中时，继续检查下一类业务状态。
        elif parts_dir.exists():
            # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
            status = "needs_label_mapping"
            # 逐行说明：计算并保存 notes，作为后续步骤使用的中间状态。
            notes = "Segmentation parts are available but must be mapped/verified before use as PE labels."
        # 逐行说明：处理所有前置条件都未命中时的默认路径。
        else:
            # 逐行说明：计算并保存 status，作为后续步骤使用的中间状态。
            status = "image_only"
            # 逐行说明：计算并保存 notes，作为后续步骤使用的中间状态。
            notes = "No segmentation parts or verified labels were found."
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        records.append(
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            CaseRecord(
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                case_id=case_id,
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                dataset="CAD-PE",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                split="public_pretrain",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                image_path=str(image_path),
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                label_path=label_path,
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                source="Hugging Face CADS mirror / IEEE DataPort CAD-PE",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                status=status,
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                notes=notes,
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            )
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return records


# 逐行说明：定义 scan_inhouse，封装一个可复用的流水线处理步骤。
def scan_inhouse(root: Path) -> list[CaseRecord]:
    # 逐行说明：计算并保存 records: list[CaseRecord]，作为后续步骤使用的中间状态。
    records: list[CaseRecord] = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for split in ("adaptation", "test"):
        # 逐行说明：计算并保存 image_dir，作为后续步骤使用的中间状态。
        image_dir = root / split / "images"
        # 逐行说明：计算并保存 label_dir，作为后续步骤使用的中间状态。
        label_dir = root / split / "labels"
        # 逐行说明：计算并保存 vessel_dir，作为后续步骤使用的中间状态。
        vessel_dir = root / split / "vessels"
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for image_path in sorted(image_dir.glob("*.nii*")):
            # 逐行说明：计算并保存 case_id，作为后续步骤使用的中间状态。
            case_id = strip_nii_suffix(image_path)
            # 逐行说明：计算并保存 label，作为后续步骤使用的中间状态。
            label = label_dir / f"{case_id}.nii.gz"
            # 逐行说明：计算并保存 vessel，作为后续步骤使用的中间状态。
            vessel = vessel_dir / f"{case_id}.nii.gz"
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            records.append(
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                CaseRecord(
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    case_id=case_id,
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    dataset="INHOUSE_AIIR",
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    split=f"inhouse_{split}",
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    image_path=str(image_path),
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    label_path=str(label) if label.exists() else "",
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    vessel_mask_path=str(vessel) if vessel.exists() else "",
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    source="United Imaging AIIR low-dose CTPA",
                    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                    status="available" if label.exists() else "missing_label",
                # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
                )
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            )
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return records


# 逐行说明：定义 write_records，封装一个可复用的流水线处理步骤。
def write_records(records: list[CaseRecord], csv_path: Path, jsonl_path: Path) -> None:
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    # 逐行说明：计算并保存 fieldnames，作为后续步骤使用的中间状态。
    fieldnames = list(asdict(records[0]).keys()) if records else list(CaseRecord("", "", "", "").__dict__.keys())
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        # 逐行说明：计算并保存 writer，作为后续步骤使用的中间状态。
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        writer.writeheader()
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for record in records:
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            writer.writerow(asdict(record))
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with jsonl_path.open("w", encoding="utf-8") as handle:
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for record in records:
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            handle.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")


# 逐行说明：定义 read_records，封装一个可复用的流水线处理步骤。
def read_records(csv_path: Path) -> list[CaseRecord]:
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return [CaseRecord(**row) for row in csv.DictReader(handle)]
