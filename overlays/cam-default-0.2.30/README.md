# 默认制造资源包 0.2.30

适用于 Procet 0.7.86。保留 [0.2.24](../cam-default-0.2.24/README.md) 中的默认四轴机床等 381 项资源，替换[五轴摇篮机床](default-pack-delta/definitions/machines/boot-5ax-bc-trunnion.json)的定义、预览映射和 13 组 STEP。共 382 项资源、1,176 个载荷文件。

默认的五轴AC摇篮机床采用左右支座，倾转轴 A 绕机器 +X，转台 C 绕随动的局部 +Z。两轴交于台面中心。保留历史编码 `BOOT-5AX-BC-TRUNNION` 和部件 ID，以便原位升级。

主轴箱相对 Z 滑块上移 178 mm，滑块在导轨上的行程保持不变。主轴量规面范围由 102–610 mm 改为 280–788 mm，行程仍为 508 mm，回零和换刀占位高度为 788 mm。短刀或低工件的可达性随之变化，原有装夹需复核。XY 行程和 A 轴 −35° 至 120° 的限位不变。

以台面为 Z = 0，X = Y = C = 0、Z = 280 mm 时，STEP 主轴鼻端到转台的最短距离在 A = 90° 和 120° 时分别为 29.00 mm 和 46.32 mm。用半径 265 mm 的包络覆盖摇篮和转台的连续旋转，主轴箱与该包络至少相隔 15 mm。空机检查不含刀具、刀柄、夹具和工件。模型未标定，无碰撞绑定，不能用于实机安全判定。

在更新后的 Procet 0.7.86 中导入默认资源包 0.2.30，可更新来自旧默认包且未经编辑的原始草稿。手动更新入口为「机床资源 → 装配 → 应用 AC 摇篮 STEP 模型」。已编辑草稿不会被导入覆盖，已发布版本和工程快照保持原状。

## 重建

在仓库根目录使用 Node 22+ 和支持 ZIP 的 tar，根据手头的原始归档任选一条命令。输出路径须尚未占用。脚本验证输入 ZIP 摘要、逐版清单及最终的每个载荷。直接从 0.2.21 构建时会依次应用四轴和五轴增量，无需生成中间归档。

~~~powershell
node overlays/cam-default-0.2.30/build-default.mjs dist/cam-default-0.2.24.zip dist/cam-default-0.2.30.zip
node overlays/cam-default-0.2.30/build-from-0.2.21.mjs dist/cam-default-0.2.21.zip dist/cam-default-0.2.30.zip
~~~

目标 manifest.json 的 SHA-256 为 `6577af654f643f67c9b9598b94e1b8ec84f51fc0a7bec93c0b5f6e60f085a3b1`。ZIP 时间戳可能因构建环境而异。
