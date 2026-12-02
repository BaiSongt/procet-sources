# Ø4 CoroMill Dura 默认包增量

两份定义和两份自行建模的 BRep 为 1K333-0400-XA Ø4 平底刀及其 BT40 ER 参考组件。尺寸来自公开目录，装刀与刀柄保持参考包络精度。切削参数与适用材料由装机后核验。 [Sandvik Coromant 尺寸目录](https://go.sandvik.coromant.com/rs/804-BTR-348/images/CM-102J_R3%28CoroMill_Dura%29.pdf?version=0)

在持有完整资源工作副本的机器上，把增量应用到已有的 `cam-default`。目标需已有 `TCAT-H-BT40-COLLET-D1-10-A80` 参考刀柄和资源来源说明。随后用目标工作副本已有的构建命令生成默认 ZIP。

```powershell
node overlays/cam-default-dura-d4/apply.mjs "D:\code\procet-sources"
```
