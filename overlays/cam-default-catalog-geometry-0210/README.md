# EIKOSHA 和 OSG 名义刀具资源修订

`cam-default-0.2.10` 从已验证的 `0.2.7` 默认包构建，保留 GARR Ø2 刀具的性能与轴心切削目录证据，并加入两项名义几何。

- EIKOSHA CSMT Ø2.5 × 0.5 的第 160 页规格包含超微粒硬质合金、直槽、四刃和名义尺寸。该页未声明涂层。同册 CSMTL-A 的 TiAlN 对应独立型号。 [EIKOSHA 原厂目录](https://www.eiko-sha.co.jp/wp-content/uploads/2023/10/EIKO-Catalog-Vol.-7-191-1.pdf#page=1)
- OSG AE-VMS 8555840 有 4 mm 刃径、11 mm 刃长、6 mm 柄径、60 mm 总长和四刃。厂商将涂层列为 DUARISE，宿主的性能枚举暂无对应项。 [OSG 原厂目录](https://osgtool.com/content/literature/8002024CA/List%208205%20-%20A%20BRAND%20AE-VMS.pdf#page=1) · [OSG 产品规格](https://osgtool.com/8555840/)

两项工程参考均省略可选性能块，保留厂家规格、模型用途和出处。两份自行建模的 BRep 延续 0.2.8 和 0.2.9 的原始几何摘要。安装包不提供这两款的装机、进给或转速预设。实际工步仍使用项目审核过的刀具、装配和切削参数。

在本目录使用相同的确定性默认包构建器。

```powershell
python ../cam-default-garr-45037/build_default_candidate.py C:/tmp/cam-default-0.2.7.zip --out C:/tmp/default-pack-0210 --overlay ./default-pack-delta
```
