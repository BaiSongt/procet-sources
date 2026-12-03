# cam-default 0.2.12 · OSG AE-VMS Ø6 与 BT40 热缩参考装配

- `REF-OSG-8555860` 记录同一型号的名义尺寸，刀具说明和来源记载原厂轴心切削声明与 DUARISE 涂层。现有分类没有 DUARISE 枚举，结构化性能字段留空。
- `REF-A-OSG-8555860-D6-BT40` 引用同包刀具和既有 BT40 Ø6 A80 热缩刀柄。两份 BRep 采用工程代理标记，预览和碰撞引用同一装配 BRep。
- 项目装机、实际刀具尺寸与工步切入和切削参数须另行核验审批。本增量只有资源定义、名义实体、预览映射和来源说明。

从资源仓根目录使用固定的 `cam-default-0.2.11.zip` 重建。BRep 重建需要 `cadquery-ocp==7.8.1.1`。

```sh
python overlays/cam-default-osg-ae-vms-d6/build_model.py cam-default-0.2.11.zip --out model-check
python overlays/cam-default-garr-45037/build_default_candidate.py cam-default-0.2.11.zip --overlay overlays/cam-default-osg-ae-vms-d6/default-pack-delta --out dist
```

刀具本体坐标从刀尖 Z=0 起算。装配按 Procet 固定姿态碰撞坐标，原点在刀柄鼻端，+Z 朝主轴。刀尖 Z=−25 mm，刀柄量规面 Z=80 mm，两者相距 105 mm。原厂数据和装配代理的范围见 [来源说明](default-pack-delta/licenses/osg-8555860-source-notes.md)。
