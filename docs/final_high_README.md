# final_high README
- 目标：tea_shoot 可采摘茶梢（单芽/一芽一叶/一芽二叶），selective 标注
- 人审通过：high 新框 631 个（status=new, tier=high）；medium 1415 个仍为 pending；low 4441 个 ignored
- 现有官方标签全部保留
- final_high/sources: 123 个源图全图标签
- final_high/tiles: 11808 个 tile 标签（预标 tile 用 high 标签覆盖；其他保留原标签）
- final_high/final_split: 源图 8:1:1 划分（train 9312/val 1248/test 1248；无源图重叠）
- 验证：5 列、单类 0、坐标 [0,1]、无坏行；源图标签 34,360 框；tile 标签 70,618 框；空 tile 2,425
