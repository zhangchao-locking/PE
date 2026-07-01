# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import numpy as np
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import SimpleITK as sitk
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from scipy.ndimage import binary_erosion, distance_transform_edt


# 逐行说明：定义 dice_score，封装一个可复用的流水线处理步骤。
def dice_score(pred: np.ndarray, gt: np.ndarray) -> float:
    # 逐行说明：计算并保存 pred，作为后续步骤使用的中间状态。
    pred = pred.astype(bool)
    # 逐行说明：计算并保存 gt，作为后续步骤使用的中间状态。
    gt = gt.astype(bool)
    # 逐行说明：计算并保存 denom，作为后续步骤使用的中间状态。
    denom = int(pred.sum() + gt.sum())
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if denom == 0:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return 1.0
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return float(2.0 * np.logical_and(pred, gt).sum() / denom)


# 逐行说明：定义 surface_distances，封装一个可复用的流水线处理步骤。
def surface_distances(pred: np.ndarray, gt: np.ndarray, spacing_zyx: tuple[float, float, float]) -> np.ndarray:
    # 逐行说明：计算并保存 pred，作为后续步骤使用的中间状态。
    pred = pred.astype(bool)
    # 逐行说明：计算并保存 gt，作为后续步骤使用的中间状态。
    gt = gt.astype(bool)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if not pred.any() or not gt.any():
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return np.array([np.inf], dtype=np.float32)
    # 逐行说明：计算并保存 pred_surface，作为后续步骤使用的中间状态。
    pred_surface = np.logical_xor(pred, binary_erosion(pred))
    # 逐行说明：计算并保存 gt_surface，作为后续步骤使用的中间状态。
    gt_surface = np.logical_xor(gt, binary_erosion(gt))
    # 逐行说明：计算并保存 dt_gt，作为后续步骤使用的中间状态。
    dt_gt = distance_transform_edt(~gt_surface, sampling=spacing_zyx)
    # 逐行说明：计算并保存 dt_pred，作为后续步骤使用的中间状态。
    dt_pred = distance_transform_edt(~pred_surface, sampling=spacing_zyx)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return np.concatenate([dt_gt[pred_surface], dt_pred[gt_surface]]).astype(np.float32)


# 逐行说明：定义 hd95_mm，封装一个可复用的流水线处理步骤。
def hd95_mm(pred: np.ndarray, gt: np.ndarray, spacing_zyx: tuple[float, float, float]) -> float:
    # 逐行说明：计算并保存 distances，作为后续步骤使用的中间状态。
    distances = surface_distances(pred, gt, spacing_zyx)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if np.isinf(distances).any():
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return float("inf")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return float(np.percentile(distances, 95))


# 逐行说明：定义 image_to_array，封装一个可复用的流水线处理步骤。
def image_to_array(image: sitk.Image) -> np.ndarray:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sitk.GetArrayFromImage(image) > 0


# 逐行说明：定义 segmentation_metrics，封装一个可复用的流水线处理步骤。
def segmentation_metrics(pred: sitk.Image, gt: sitk.Image) -> dict[str, float]:
    # 逐行说明：计算并保存 pred_arr，作为后续步骤使用的中间状态。
    pred_arr = image_to_array(pred)
    # 逐行说明：计算并保存 gt_arr，作为后续步骤使用的中间状态。
    gt_arr = image_to_array(gt)
    # 逐行说明：计算并保存 spacing_xyz，作为后续步骤使用的中间状态。
    spacing_xyz = pred.GetSpacing()
    # 逐行说明：计算并保存 spacing_zyx，作为后续步骤使用的中间状态。
    spacing_zyx = (spacing_xyz[2], spacing_xyz[1], spacing_xyz[0])
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "dice": dice_score(pred_arr, gt_arr),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "hd95_mm": hd95_mm(pred_arr, gt_arr, spacing_zyx),
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }


# 逐行说明：定义 classification_metrics，封装一个可复用的流水线处理步骤。
def classification_metrics(rows: list[dict[str, bool | int | float]]) -> dict[str, float]:
    # 逐行说明：计算并保存 tp，作为后续步骤使用的中间状态。
    tp = sum(1 for row in rows if row["gt_positive"] and row["pred_positive"])
    # 逐行说明：计算并保存 tn，作为后续步骤使用的中间状态。
    tn = sum(1 for row in rows if not row["gt_positive"] and not row["pred_positive"])
    # 逐行说明：计算并保存 fp，作为后续步骤使用的中间状态。
    fp = sum(1 for row in rows if not row["gt_positive"] and row["pred_positive"])
    # 逐行说明：计算并保存 fn，作为后续步骤使用的中间状态。
    fn = sum(1 for row in rows if row["gt_positive"] and not row["pred_positive"])
    # 逐行说明：计算并保存 sensitivity，作为后续步骤使用的中间状态。
    sensitivity = tp / (tp + fn) if tp + fn else 0.0
    # 逐行说明：计算并保存 specificity，作为后续步骤使用的中间状态。
    specificity = tn / (tn + fp) if tn + fp else 0.0
    # 逐行说明：计算并保存 fp_per_case，作为后续步骤使用的中间状态。
    fp_per_case = sum(float(row.get("false_positive_components", 0)) for row in rows) / len(rows) if rows else 0.0
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return {
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "tp": float(tp),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "tn": float(tn),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "fp": float(fp),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "fn": float(fn),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "sensitivity": float(sensitivity),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "specificity": float(specificity),
        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
        "false_positives_per_case": float(fp_per_case),
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    }
