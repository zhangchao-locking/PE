# 院内低剂量 CTPA 体素级标注与质控规范

## 标注对象

- 主标签：肺动脉血栓，二值标签 `1`。
- 可选辅助结构：肺动脉 / 肺血管 ROI，来自 TotalSegmentator 或人工修订。
- 可选备注：小栓子、边界不确定、运动伪影、AIIR 重建伪影、造影剂充盈欠佳。

## 推荐目录

```text
data/inhouse/adaptation/images/<case_id>.nii.gz
data/inhouse/adaptation/labels/<case_id>.nii.gz
data/inhouse/adaptation/vessels/<case_id>.nii.gz

data/inhouse/test/images/<case_id>.nii.gz
data/inhouse/test/labels/<case_id>.nii.gz
data/inhouse/test/vessels/<case_id>.nii.gz
```

## 质控清单

- 图像与标签 spacing、origin、direction 一致。
- 标签只包含 `0/1`。
- 栓子边界按血管腔内低充盈缺损体素勾画。
- 小栓子保留，不因体积小而删除；后处理阈值由算法评估决定。
- 分叉处标签不越过真实缺损边界。
- 明显伪影病例在 manifest 的 `notes` 字段标记。
- 独立测试集锁定后不得参与训练、调参或阈值选择。

## Kappa 与 bad case

如有第二读片者，可将复核标签存为：

```text
data/inhouse/qc/reader2/<case_id>.nii.gz
```

建议记录：

- Dice / HD95。
- 争议位置。
- 是否影响 PE 阳性判断。
- 是否纳入 bad case 分析。

