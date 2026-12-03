# OSG 8555860 和参考热缩装配的来源

OSG 的 AE-VMS EDP 8555860 目录给出平底、可轴心切削、刃径 Ø6 mm（+0/−0.020 mm）、柄径 Ø6 mm h6、刃长 13 mm、总长 60 mm 和 4 刃。刀具采用硬质合金、DUARISE 涂层和 37–40° 变螺旋，无内冷孔。目录包含 Ti-6Al-4V 应用，实际材料、切入和切削条件仍须按工步验证。 [OSG 加拿大产品页](https://osgcanada.com/8555860/) · [OSG 美国产品页](https://osgtool.com/8555860/) · [原厂 AE-VMS List 8205](https://osgtool.com/content/literature/8002024CA/List%208205%20-%20A%20BRAND%20AE-VMS.pdf)

原厂技术说明将 DUARISE 描述为 AlCr 系复合多层涂层。Procet 0.7.69 的结构化刀具性能要求已知涂层枚举，且其中没有 DUARISE。目录声明记录在来源与刀具说明中，轴心切入和材料参数资格保持未批准。 [OSG DUARISE 技术说明](https://faq.osg.co.jp/faq/show/941?site_domain=default)

刀具为按上述尺寸独立绘制的名义 Ø6 mm × 60 mm 回转实体，从刀尖 `Z=0` 向柄部为 +Z。装配沿用 `cam-default` 0.2.11 已分发的 `TCAT-H-BT40-SHRINK-FIT-D6-6-A80` 工程参考刀柄和其来源说明 `licenses/source-notes.md`，将刀具放于刀柄坐标 `Z=−25…35 mm` 后取实体并集。25 mm 伸出和 105 mm 量规长度用于工程评估。热缩孔实际深度、夹持、动平衡、量规和机床干涉须按实物核验。

独立绘制的两份包络采用 Apache-2.0。包内分发来源文字与自建包络。制造商 CAD、图像和切削条件表保留在厂商网站。
