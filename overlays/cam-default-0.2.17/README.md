# 默认制造资源 0.2.17

增加 OSG HYP-ALDO-5D 7740600 Ø6 内冷钻头、BT40 参考组件、6061-T6 钻削资料和参考预设。厂家切削表提供变形铝工况，具体料态及工程批准仍由 Procet 管理。 [OSG 尺寸表](https://www.osg.co.jp/media_dl/flier/file/h_34.pdf#page=6) [OSG 切削表](https://www.osg.co.jp/media_dl/flier/file/h_34.pdf#page=12)

使用 Node 22+、支持 ZIP 的 `tar` 与本地 `cam-default-0.2.14.zip` 重建包。脚本校验基线 ZIP、目标清单和全部载荷的摘要。

```text
node overlays/cam-default-0.2.17/build-default.mjs cam-default-0.2.14.zip cam-default-0.2.17.zip
```

目标包使用 Procet 0.7.81 的钻削资料读取能力。验收项目使用 A01 既有精确刀柄修订。
