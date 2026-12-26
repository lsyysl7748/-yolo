# 航拍茶芽小目标检测：数据构建与模型评测

针对无人机航拍茶芽小目标检测的数据构建与模型对比实验。工作内容包括：源图切片检查与标签核查、YOLO11n 预标注与分级复核、最终标签合并、按源图隔离的数据划分，以及 YOLO11s / YOLO11l / YOLOv5s 的训练与验证对比。

> 原始航拍源图来自 TSDet-UAV 数据集（Wei et al., Electronics 2026, 15, 2205）。本仓库只包含我编写的代码、划分清单和说明，不包含原始图像、生成标签、模型权重和训练日志。

## 数据构建

| 项目 | 数量 |
|---|---|
| 使用的源图 | 123 张（源数据集共 124 张，DJI_0040 无标签被排除） |
| 640×640 切片 | 11,808 张（每张源图 96 张） |
| 划分（按源图隔离） | 训练 9,312 / 验证 1,248 / 测试 1,248 |
| 类别 | 1 类：`shoot`（只标可采摘芽叶组合） |
| 最终源图级标签框数 | 34,360 |
| 最终切片级标签框数 | 70,618 |
| 空标签切片 | 2,425 |

预标注与复核流程：

1. 用 YOLO11n 在切片上生成候选框；
2. 按置信度分为高/中/低三档：high ≥ 0.4，medium 0.2–0.4，low < 0.2；
3. 原有官方标签全部保留；高置信新框 631 个经人工复核接受，medium 1,415 个保留为待确认，low 4,441 个忽略；
4. 合并后生成最终切片标签与源图标签，并按源图划分 train / val / test，避免同一源图泄漏到不同集合。

详细统计见 `docs/final_high_README.md`。

## 模型评测

训练配置为 640×640、batch 16、SGD、`lr0=0.01`、余弦退火、目标 300 轮；使用早停。以下为验证集上的最佳结果（测试集未做正式评测）：

| 模型 | 参数量 | mAP@0.5 | mAP@0.5:0.95 |
|---|---:|---:|---:|
| YOLO11s | 9.43M | 0.58896 | 0.27717 |
| YOLO11l | 25.31M | 0.59394 | 0.27886 |
| YOLOv5s | 7.02M | 0.59815 | 0.26437 |

三个模型都在 300 轮前早停。YOLO11l 的参数量约为 YOLO11s 的 2.68 倍，但验证精度提升很小。

## 目录结构

```text
.
├─ prelabel/                 # 预标注生成、分档、合并、人工复核状态管理和校验脚本
├─ scripts/                  # 数据合并、服务器数据准备、YOLO11s/11l 训练脚本
├─ splits/                   # 按源图划分的切片名清单（train/val/test）
├─ configs/                  # YOLO11 / YOLOv5 的 data yaml 示例（路径需替换）
├─ docs/
│   └─ final_high_README.md  # 最终标签包统计与说明
├─ README.md
└─ requirements.txt
```

## 环境

```bash
pip install -r requirements.txt
```

YOLO11 系列需要支持 YOLO11 的 Ultralytics 版本；YOLOv5s 对比实验使用 Ultralytics YOLOv5 v7.0 单独训练。

## 运行说明

代码保留了实验室服务器上的绝对路径（如 `D:\work\lsy\...`、`D:\data1\...`），在本地或其他机器运行前需要改成自己的路径。主要顺序：

1. 准备 640×640 切片和初始标签；
2. 用 `prelabel/train_prelabel.py` 训练预标注模型，或使用已有权重；
3. `prelabel/infer_prelabels.py` 生成预标注候选框；
4. `prelabel/merge_prelabels.py`、`make_candidate_table.py`、`make_tiers.py` 生成分级候选表；
5. 人工复核后用 `finalize_from_decisions.py`、`finalize_high.py` 生成最终标签；
6. `scripts/build_final_dataset.py` 合并图像和标签并写出划分/YAML；
7. `scripts/train_student_yolo11s.py`、`train_teacher_yolo11l.py` 训练 YOLO11s/11l；
8. YOLOv5s 使用 YOLOv5 v7.0 的 `train.py` 和 `configs/data_final_high_v5.yaml`（路径需替换）训练。

## 说明

- 本仓库不包含数据集、权重和训练日志；请按上述流程准备。
- 训练脚本中的参数设置（优化器、学习率、数据增强、早停等）均保留原实验值。
- 当前验证结果仅用于模型对比；未做测试集正式评测。
