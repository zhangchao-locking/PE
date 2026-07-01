# 低剂量 CTA 肺动脉栓塞 AI 检测与定量分析系统

技术方案 V3.0 的首版工程实施：面向联影 AIIR 低剂量肺动脉 CTA，完成数据接入、预处理、nnU-Net v2 数据准备、PE 推理后处理、定量分析、结构化报告和独立测试集评估入口。

## 快速开始

```powershell
# 1. 建立环境
conda env create -f environment.yml
conda activate pe-cta

# 2. 生成病例索引
python scripts/build_dataset_index.py

# 3. DICOM 转 NIfTI
python scripts/dicom_to_nifti.py --input data/raw/example_dicom --output data/processed/nifti --output-name case_001.nii.gz

# 4. 预处理：1mm3 重采样 + PE 窗 + CLAHE
python scripts/preprocess_enhance.py --input data/processed/nifti/case_001.nii.gz --output data/processed

# 5. 准备 nnU-Net v2 数据集
python scripts/prepare_nnunet_dataset.py --case-index data/manifests/case_index.csv

# 6. 推理/报告。有模型时传 --model；已有预测时传 --prediction
python scripts/infer_pe.py --input data/processed/case_001_preprocessed.nii.gz --output-dir reports/case_001
```

## 技术路线

```text
DICOM/AIIR -> 标准化预处理与增强 -> TotalSegmentator 血管 ROI -> 三级 ROI
-> 多任务 nnU-Net v2 -> 四层假阳性抑制 -> 定量分析(PAOI等) -> 结构化报告
```

## 当前已实施

- `src/pe_cta/io.py`：DICOM series 发现与 NIfTI 转换。
- `src/pe_cta/preprocess.py`：HU 裁剪、PE 窗、CLAHE、1mm3 重采样。
- `src/pe_cta/dataset.py`：公开集和院内 adaptation/test 病例索引。
- `src/pe_cta/cad_pe.py`：CAD-PE 分片标签合并。
- `src/pe_cta/postprocess.py`：阈值化、血管约束、连通域过滤、体积和 PAOI。
- `src/pe_cta/metrics.py`：Dice、HD95、敏感度、特异度、平均假阳性。
- `src/pe_cta/reporting.py`：JSON/TXT 结构化报告。

## 数据原则

- 公开集：CAD-PE / READ / FUMPE，用于预训练。
- 院内适配集：5-8 例，仅用于域适应。
- 院内测试集：22-25 例，锁定隔离，只用于最终无偏验证。
- 院内体素级标注放入 `data/inhouse/{adaptation,test}/labels`。
- TotalSegmentator 或人工修订血管掩码放入 `data/inhouse/{adaptation,test}/vessels`。

## 文档

- 实施计划：`docs/IMPLEMENTATION_PLAN.md`
- 标注质控：`docs/ANNOTATION_QC.md`
- 交付物清单：`docs/DELIVERABLES.md`

## 注意

无模型权重时，`scripts/infer_pe.py` 会输出空预测并在报告中标记 warning，仅用于验证软件流程；临床可用结果必须来自训练/验证后的模型并经医生复核。
