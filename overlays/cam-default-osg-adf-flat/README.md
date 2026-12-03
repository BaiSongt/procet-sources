# OSG 3330700 平底钻目录资源

0.2.11 在已验证的默认包 0.2.10 上加入 `REF-OSG-3330700`。原厂尺寸为刃径 7 mm、刃长 30 mm、端面至柄 32 mm、总长 70 mm、柄径 6 mm。系列为 ADF-2D，平底钻尖用现有单孔钻头类型的 180° 表达。 [OSG 3330700 产品](https://osgtool.com/3330700/) · [OSG List 5700](https://osgtool.com/content/literature/8002024CA/List%205700%20-%20A%20BRAND%20ADF-2D.pdf#page=3)

模型由名义母线绕 Z 轴旋转而成。刃区为圆柱，肩部按 2 mm 的线性过渡近似。OCCT 原生回读校验了平底端面、单个实体、圆柱直径和体积。包中仅提供名义刀具几何。实际刀柄、装夹、切削参数和孔出口由工程批准。

```powershell
python ../cam-default-garr-45037/build_default_candidate.py C:/tmp/cam-default-0.2.10.zip --out C:/tmp/default-pack-0211 --overlay ./default-pack-delta
```
