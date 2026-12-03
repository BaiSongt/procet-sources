# OSG 8555840 长刃 Ø4 默认资源增量

`cam-default-0.2.9` 在 0.2.8 基线上新增 `REF-OSG-8555840`，保留 A01 外圈待核验的长刃小径刀候选。OSG 目录给出 AE-VMS 8555840 的刃径 4 mm、刃长 11 mm、柄径 6 mm、总长 60 mm、四刃和 DUARISE 涂层。 [OSG List 8205 目录](https://osgtool.com/content/literature/8002024CA/List%208205%20-%20A%20BRAND%20AE-VMS.pdf#page=1) · [OSG 产品页](https://osgtool.com/8555840/)

包络按刃和柄两个名义圆柱重建。刀肩以名义刃长近似，工艺选用需另核对实际刀具、刀柄与 BT40 接口、装夹和连续扫掠。刃长用于几何核对，目录的轴向及径向切深取值另行适用。本资源不含转速、进给与刀具装配预设。

从本目录复用平底刀建模和包构建脚本。

```powershell
python ../cam-default-garr-45037/build_model.py --out C:/tmp/osg-8555840/generated --definition ./default-pack-delta/definitions/cutter/osg-8555840.json
python ../cam-default-garr-45037/build_default_candidate.py C:/tmp/cam-default-0.2.8.zip --out C:/tmp/osg-8555840/dist --overlay ./default-pack-delta
```
