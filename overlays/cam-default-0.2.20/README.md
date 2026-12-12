# 默认制造资源 0.2.20

新增「默认的五轴BC摇篮机床」草稿，编码 `BOOT-5AX-BC-TRUNNION`，预设 `default_5axis_bc_trunnion`。保留 0.2.17 的 365 项资源。增量包含机床定义、装配预览映射和 13 组分体 STEP。

参数来自用户提供的 JSON，几何按 HTML 原型重建。输入摘要保存在[机床定义](default-pack-delta/definitions/machines/boot-5ax-bc-trunnion.json)中。刀具侧 Y → X → Z → BT40 主轴，工件侧 B → C。主轴量规面回零高度为 610 mm，转台安装面位于 Z = 0。演示刀具、工装、工件与外罩不进入机床。

STEP 仅供参考显示。未提供的切削进给上限和换刀位置分别以 1 mm/min 和回零位置占位。使用前须核对控制器、轴向、枢轴和安装基准。未绑定碰撞几何，不自动发布。仅供本地参考，公开分发前须另行确认许可。

在仓库根目录使用 Node 22+ 和支持 ZIP 的 `tar` 重建。脚本沿用 0.2.14 基线，依次校验 0.2.17、0.2.20 两份清单和最终载荷。目标 ZIP 须使用尚未占用的路径。

```powershell
node overlays/cam-default-0.2.20/build-default.mjs dist/cam-default-0.2.14.zip dist/cam-default-0.2.20.zip
```
