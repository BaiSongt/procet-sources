# GARR 45037 默认资源增量

将固定的 `cam-default-0.2.6.zip` 扩为 `cam-default-0.2.7.zip`。该版本只加入 `REF-GARR-45037` 一项，并将最低 Procet 版本设为 0.7.59，确保宿主保存及回读轴心切削目录字段。资源是 GARR TOOL 820MA EDP 45037 的可追溯工程参考。制造商目录确认方头轴心切削、双刃、Ø2 刃径、刃长 8 mm、Ø3 刀杆及总长 38 mm。 [GARR TOOL 原始目录](https://www.garrtool.com/wp-content/uploads/2018/11/END_MILLS.pdf#page=14)

包络是两段名义圆柱，刀肩以刃长近似。BRep 的显示和碰撞用途均带 `procedural_proxy` 证据。不附带制造商 CAD、实体刀具量测、夹持、材料资格或转速和进给预设。施工前须独立核验实体刀具和已安装装配，再结合实际父料和工步确定允许的切入。 [资源来源](default-pack-delta/licenses/garr-45037-source-notes.md)

使用 CadQuery 2.7.0 复建 BRep 和 STEP。脚本回读两种格式，并用独立几何体积和边界核验两段名义规格。

```powershell
python build_model.py --out C:/tmp/garr-45037/generated
python build_default_candidate.py C:/tmp/cam-default-0.2.6.zip --out C:/tmp/garr-45037/dist
```

第二条命令检查基线 ZIP、所有保留文件、新增文件、CRC 与清单摘要。新增 BRep 的 SHA-256 也记录在清单增量里，可与重建的同路径 BRep 对拍。输入 ZIP 的 SHA-256 为 `2d21f9980760e1733c721f0dce04314c7e8e35c9e1fb5080164250f12d093e63`。新增包和清单摘要由运行回执输出。
