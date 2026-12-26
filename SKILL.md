---
name: nunu
description: 设计日系短绒布偶，换发型、眼睛、嘴型、肤色、眼镜、发夹、日常衣服、动物睡衣、圣诞装和挂绳，也能做两只牵手、贴贴、碰头的合照，或装进透明娃包。输出透明 PNG、拎起后自然摆动的 GIF 和可以拖动的离线 HTML。
---

# 努努布偶

当用户要制作、换装或调整日系短绒娃、棉花娃娃、努努挂件和娃包时，使用随包绘制引擎。保留用户已选的造型和输出格式。

## 制作

1. 按需查阅 [配方手册](references/design.md)。手册包含眼型、表情、衣服叠穿、发片裁剪、刺绣、眼镜、发夹、挂绳、娃包和双人动作。可从 [单娃](examples/first.json)、[拎起](examples/lift.json)、[合照](examples/pair.json)、[娃包](examples/bags.json) 或 [眼镜和发夹](examples/clips.json) 选一份开始。
2. 在当前项目写一份 `design.json`，一件作品用一个对象，多件用数组。每件都填独立的 `out`，路径相对于输出目录。保留配方便于后续局部修改。
3. 将下面的 `NUNU_DIR` 换成本文件所在目录。使用已安装 [依赖](requirements.txt) 的 Python，从用户项目目录执行。将作品保存在项目中。

```sh
python "$NUNU_DIR/scripts/create.py" design.json -o output
```

```json
{"out":"doll.png","preset":"silver","outfit":"bear","mouth":"cat"}
```

4. 检查成品是否符合请求，交付文件和可复用配方。静图选 PNG，循环动画选 GIF，拖动交互选 HTML。娃包只支持单人 PNG。已有同名文件时换新文件名或输出目录。
