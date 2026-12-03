# EIKOSHA CSMT 微型 T 槽刀默认资源增量

`cam-default-0.2.8` 在 0.2.7 基线上新增 `REF-EIKO-CSMT-D2P5-W0P5`。EIKOSHA 的 CSMT 目录将其列为方槽和 T 槽用四刃硬质合金工具，盘径 2.5 mm、盘厚 0.5 mm、颈径 1.25 mm、颈长 3.5 mm、柄径 4 mm、总长 40 mm。 [制造商产品页](https://www.eiko-sha.co.jp/cutter/csmt/) · [制造商目录第 160 页](https://www.ymkt.co.jp/pdf/EIKO-CATALOG-202100.pdf#page=191)

BRep 是切削盘、颈和刀柄的三个名义回转段，供资源选择、展示与初步空间核对。目录的磨削、盘面退让、肩部锥度与公差需由实际刀具和装机测量核验。资源不含工艺预设。原有 Ø10 至 Ø40 参考规格随包保留。

从当前目录用 CadQuery 2.7.0 复建零件，然后从固定的 0.2.7 包生成候选。构建器核对所有原文件摘要、增量和完整 ZIP 目录。

```powershell
python build_model.py --out C:/tmp/eiko-csmt/generated
python ../cam-default-garr-45037/build_default_candidate.py C:/tmp/cam-default-0.2.7.zip --out C:/tmp/eiko-csmt/dist --overlay ./default-pack-delta
```
