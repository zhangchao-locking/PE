# 交付物清单

## 软件与算法

- CLI 工程流水线：`scripts/*.py`
- 核心算法包：`src/pe_cta`
- nnU-Net v2 数据集准备脚本：`scripts/prepare_nnunet_dataset.py`
- ONNX 推理入口：`scripts/infer_pe.py`
- 后处理与定量分析：`src/pe_cta/postprocess.py`

## 数据与实验

- 数据下载清单：`data/manifests/public_pe_datasets_manifest.*`
- 病例级索引：`data/manifests/case_index.*`
- 独立测试集评估结果：`reports/evaluation.json`
- bad case 与标注质控记录：建议放入 `reports/qc/`

## 文档

- 技术实施计划：`docs/IMPLEMENTATION_PLAN.md`
- 标注与质控规范：`docs/ANNOTATION_QC.md`
- 本交付物清单：`docs/DELIVERABLES.md`

## 后续增强

- 接入 TotalSegmentator 自动生成血管 ROI。
- 接入 nnU-Net v2 多任务训练配置。
- 增加孕产妇专题分层分析表。
- 增加低剂量与标准剂量等效性统计模块。
- 增加 GUI 或 Web 原型。

