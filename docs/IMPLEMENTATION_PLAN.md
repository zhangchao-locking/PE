# 低剂量 CTA 肺动脉栓塞 AI 检测与定量分析系统实施计划

## 1. 工程目标

本仓库按《低剂量 CTA 肺动脉栓塞人工智能检测与定量分析系统技术方案 V3.0》实施首版可运行工程骨架，覆盖：

- DICOM / NIfTI 数据接入与标准化预处理。
- CAD-PE / READ / FUMPE 公开数据预训练准备。
- 院内 AIIR 低剂量 CTPA 域适应集与独立测试集隔离管理。
- TotalSegmentator 血管掩码接入位置预留。
- nnU-Net v2 数据集导出。
- PE 分割后处理、假阳性抑制、定量分析与结构化报告。
- 独立测试集验收指标评估。

## 2. 目录约定

```text
data/
  raw/                  # 原始公开数据与院内脱敏输入
  inhouse/
    adaptation/         # 5-8 例域适应，不进入独立测试
      images/
      labels/
      vessels/
    test/               # 22-25 例锁定测试集
      images/
      labels/
      vessels/
  processed/            # 预处理输出
  nnunet/               # nnU-Net v2 DatasetXXX 目录
  manifests/            # case_index、下载清单、数据锁定表
models/                 # ONNX / PyTorch / nnU-Net 权重
reports/                # 推理报告和评估结果
src/pe_cta/             # 核心 Python 包
scripts/                # 可执行 CLI
```

## 3. 数据闭环

1. 公开集预训练：`CAD-PE / READ / FUMPE` 放入 `data/raw`。
2. 院内适配：`data/inhouse/adaptation/images|labels|vessels`。
3. 院内测试：`data/inhouse/test/images|labels|vessels`，只用于最终验证。
4. 标注标签统一为二值 NIfTI：`0=背景, 1=肺动脉血栓`。
5. TotalSegmentator 输出的肺动脉或血管区域作为 `vessels/<case_id>.nii.gz`，用于 ROI 和后处理约束。

## 4. 标准运行流程

### 4.1 建立数据索引

```powershell
python scripts/build_dataset_index.py
```

输出：

- `data/manifests/case_index.csv`
- `data/manifests/case_index.jsonl`

### 4.2 DICOM 转 NIfTI

```powershell
python scripts/dicom_to_nifti.py --input data/raw/inhouse_case_001/dicom --output data/inhouse/adaptation/images --output-name case_001.nii.gz
```

### 4.3 预处理

```powershell
python scripts/preprocess_enhance.py --input data/inhouse/adaptation/images/case_001.nii.gz --output data/processed
```

预处理内容：

- 1 mm3 重采样。
- HU 裁剪。
- PE 专用窗宽窗位。
- 逐层 CLAHE 增强。
- 输出 `[0, 1]` float32 NIfTI。

### 4.4 CAD-PE 标签合并

CAD-PE mirror 将部分标签拆成 `part_551` 等多个结构，先合并为单个血栓二值 mask：

```powershell
python scripts/merge_cad_pe_segmentations.py
python scripts/build_dataset_index.py
```

### 4.5 导出 nnU-Net v2 数据集

```powershell
python scripts/prepare_nnunet_dataset.py --case-index data/manifests/case_index.csv
```

后续训练命令示例：

```powershell
nnUNetv2_plan_and_preprocess -d 501 --verify_dataset_integrity
nnUNetv2_train 501 3d_fullres 0
```

## 5. 推理与报告

有模型时：

```powershell
python scripts/infer_pe.py --input data/processed/case_001_preprocessed.nii.gz --model models/pe_cta.onnx --vessel-mask data/inhouse/test/vessels/case_001.nii.gz --output-dir reports/case_001
```

已有 nnU-Net 预测时：

```powershell
python scripts/infer_pe.py --input data/processed/case_001_preprocessed.nii.gz --prediction nnunet_results/case_001.nii.gz --vessel-mask data/inhouse/test/vessels/case_001.nii.gz --output-dir reports/case_001
```

输出：

- `*_pe_mask.nii.gz`
- `*_report.json`
- `*_report.txt`

## 6. 验收评估

```powershell
python scripts/evaluate_predictions.py --case-index data/manifests/case_index.csv --pred-dir reports/pred_masks --out reports/evaluation.json
```

验收目标：

- 敏感度 >= 90%
- 特异度 >= 80%
- 平均假阳性 <= 2 个/例
- Dice >= 0.75
- HD95 <= 3 mm

## 7. 当前边界

- 本次实施提供工程骨架、数据准备、后处理、评估与报告闭环。
- 模型训练需要完整标签、GPU 环境和训练时长；仓库已预留 nnU-Net v2 数据导出与 ONNX 推理入口。
- 无模型参数时，推理脚本会生成空预测并在报告中写入 warning，不会伪装临床结果。


## 8. CADS/CAD-PE 分片标签注意事项

当前 CADS mirror 的 `segmentations/<case_id>/cad_pe_*_part_*.nii.gz` 文件包含多值分割编码，不能直接假设所有非零体素都是 PE 血栓。仓库规则如下：

- `scripts/merge_cad_pe_segmentations.py` 只输出 `labels_candidate` 候选 mask，用于检查与映射。
- 只有确认语义为 PE GT 的标签才能放入 `labels_verified/<case_id>.nii.gz`。
- `scripts/prepare_nnunet_dataset.py` 只会使用 `status=available` 且存在 `label_path` 的病例，避免未确认标签进入训练。
