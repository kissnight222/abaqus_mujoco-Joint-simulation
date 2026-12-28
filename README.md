# Abaqus–MuJoCo 联合仿真 Demo

本仓库只包含人工构造的简化算例、计算脚本及示例数值结果。将 MuJoCo 的多体动力学和关节控制与 Abaqus/Explicit 的实体接触和结构变形进行双向交换。

## 从哪里开始

下载仓库后，在浏览器打开 `solid_leg_5k/report.html`。无需求解器即可查看五章说明、整腿运动与实体脚掌应力回放、建模示意图、双向交互流程和结果对照。GitHub 文件预览不执行交互脚本，请下载后打开 HTML。

| 目录 | 简化算例 | 主要入口 |
|---|---|---|
| mj_abq_demo | 单自由度碰撞，离线波形迭代原型 | run.py |
| mj_abq_online | 单自由度 2 ms 在线通信验证 | run.py |
| impact20 | 单自由度完整 20 ms 碰撞与回弹 | common.py、live.py |
| impact6_full | 六自由度斜碰撞，含摩擦与阻尼 | run.py；web6/report.html |
| leg_drop | 简化单腿、刚性脚与弹性垫，1 kHz PD | run.py、leg.py；leg.html |
| solid_leg_5k | 简化单腿、实体脚与刚性地面，5 kHz PD | run.py、passive.py、replay.py；report.html |
| coupling_demo | MPC BEAM、Kinematic、Distributing 显式能量对照 | run.py；report.html |

阶段之间的材料、质量和控制配置不同，不能把差异直接归因于某一种建模改动。

## 环境与安装

已验证的原始环境为 Windows、Abaqus/Explicit 2024、MuJoCo 4.0、Intel oneAPI Fortran ifx 2025.3 和 MSVC 14.44。Abaqus 与编译器需要自行合法安装，仓库不包含求解器、编译器或许可证。

在独立 Python 环境执行：

```powershell
python -m pip install -r requirements.txt
python tools/unpack_results.py
python tools/check_bundle.py
```

运行脚本通过 `ABAQUS_COMMAND` 找到 Abaqus，默认值为 `abaqus`。复制 `configure.example.cmd` 为 `configure.local.cmd`，编辑安装路径后，在 cmd.exe 中运行。也可直接在已初始化 ifx、MSVC 的命令行中使用脚本。`VS_VCVARSALL` 和 `ONEAPI_VARS` 可交给共用的 `mj_abq_demo/compiler/check.cmd` 初始化。

建议先执行 `abaqus verify -user_exp`。在线求解使用本机回环 TCP、单 CPU、双精度。每次会创建临时工作目录。为减少 Windows 路径编码问题，建议将仓库和 TEMP 放在英文路径下。

## 运行实体脚掌算例

先恢复示例 CSV。在 `solid_leg_5k` 目录内运行：

```powershell
python replay.py
```

这一步仅依赖 MuJoCo，复算修正接触模型的标准和柔顺 PD。`foot_corrected.xml` 包含初始 keyframe，闭环控制由 replay.py 实现。

带有限元的求解需要 Abaqus 与编译器：

```powershell
python run.py pd
python run.py soft
python passive.py
python compare_main.py
python build_web.py
```

`run.py` 为在线联合，`passive.py` 为无主动控制的独立 Abaqus，保留机械阻尼、初始速度、重力和接触。`ref.py pd`、`ref.py soft` 是辅助核查组，使用 Fortran 实现相同 PD，不属于报告中的无控制基线。

运行可能覆盖同名示例结果。网页内嵌全部展示数据，可直接阅读。`motion.json`、`passive/motion.json` 和 `solid_view.json` 是随包保存的示例场输出。重新求解后，需用 motion.py、view.py 对新 ODB 提取相应 JSON，再重建网页，避免使用旧动画。新 ODB 不在包中。

## 其他算例

保留各目录同级关系，在线 Demo 共用 `mj_abq_demo/compiler`。

- impact6_full：执行 `python run.py ref` 和 `python run.py`，分别生成独立 Abaqus 与在线结果。把临时目录中的结果归档后，按 analyze.py 的目录参数分析。
- leg_drop：执行 `python leg.py`，再执行 `python run.py off`、`python run.py soft`、`python run.py pd`，随后 `python analyze.py`。网页为随包归档文件。
- coupling_demo：执行 `python run.py`、`python extract_all.py`、`python report.py`。DCOUP3D 工况预期在 Explicit 预处理失败，不能当作成功的能量对照。
- impact20：执行 `python common.py`（独立 Abaqus）和 `python live.py`（在线），程序打印临时目录。分析脚本使用随包示例 NPZ、CSV 和 XML。早期脚本按固定目录与步数编写，修改配置时需同步核对提取及绘图逻辑。

## 接口与质量分配

MuJoCo 接收 Abaqus 参考点反力、反力矩的反号，更新控制和运动，再回传同一点的世界系线速度与角速度。当前使用上一增量载荷显式顺序交换，步内不迭代。

实体脚 Demo 将 0.108 kg 弹性体放在 Abaqus，0.242 kg 刚性安装座放在 MuJoCo，其余躯干、连杆同样在 MuJoCo。接口载荷包含实体惯性作用，地面反力与踝部反力不能混用。

这些是研究原型。初始速度、步数和历史长度分布在 model.py、bridge.for、read_odb.py，改变设置时不能只改一个文件。

## 示例结果与验证边界

标准 PD 下，无控制 Abaqus、在线联合、原始 MuJoCo 的峰值约为 1548.91、1451.45、607.86 N。控制条件不同，不能直接据此给求解器精度排序。相同控制律的独立 Abaqus 辅助核查峰值为 1450.92 N。

接触修正只拟合标准 PD。柔顺 PD 检验中的法向力 RMSE 从约 278.24 N 降至 56.93 N。材料尚未经过实物标定，不能据此宣称真实 Sim2Real 差距已经缩小。墙钟实时性、多质量稳定性与完整接口能量验证尚未全部完成。

coupling_demo 中 MPC BEAM 与 Kinematic 历史输出一致；Distributing 峰值低约 10.1%，约束罚功接近零。结论不覆盖复杂重叠约束与偏心大转动。

## 文件说明

较大 CSV 以 `.csv.gz` 保存，运行 unpack_results.py 恢复原名。小型统计 CSV、XML、NumPy 示例数据、INP 和当前报告保存在对应目录。MANIFEST.sha256 用于核对文件。

ODB、临时求解日志、编译产物、缓存和本机配置未纳入仓库，求解脚本可重新生成。上传版对运行入口进行了路径配置调整，未重跑全部商业求解器算例。可运行性自检见 tools/check_bundle.py。
