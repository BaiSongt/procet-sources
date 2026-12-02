# OSG 8555900 默认制造资源

OSG 8555900 是四刃平底刀。目录规格为刃径 Ø10 mm、刃长 22 mm、全长 80 mm、柄径 Ø10 mm，列有 Ti-6Al-4V 应用。自建展示体使用四条示意槽，单独提供 Ø10 × 80 mm 的完整圆柱碰撞包络。实际装机、材料适用和切削参数均由使用工程单独登记。 [OSG 8555900 目录](https://osgtool.com/8555900/) · [List 8205 尺寸公差和应用表](https://osgtool.com/content/literature/8002024CA/List%208205%20-%20A%20BRAND%20AE-VMS.pdf)

使用已安装的 Python 运行默认包构建。脚本校验 0.2.5 归档摘要，把冻结的新增资源定义和四份配套文件追加到 `cam-default`，保留原 1109 份载荷的字节与 SHA-256。0.2.6 共 358 项资源，归档 SHA-256 为 `2d21f9980760e1733c721f0dce04314c7e8e35c9e1fb5080164250f12d093e63`。

Procet 原生导入复验共创建 358 项，其中 337 项发布、21 项草稿。由 0.2.5 升级只新增这一支参考刀具。冷开回读的展示及碰撞 BRep 均与包内摘要一致，材料适用和切削预设保持空缺。

```powershell
python overlays/cam-default-osg-8555900/build_default_candidate.py path/to/cam-default-0.2.5.zip --out path/to/dist
```

模型可用 CadQuery 2.7 重新生成。构建会核对 BRep 和 STEP 回读的有效性、范围和体积，生成文件写在单独目录中。默认包使用随增量冻结的几何字节。

```powershell
python overlays/cam-default-osg-8555900/build_model.py --out path/to/model-check
```
