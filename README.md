# Nunu · 努努布偶

用一份 JSON 配方做一只日系短绒布偶。可以剪刘海、叠发片、换绣线、搭衣服、戴眼镜和发夹，再把娃装进透明窗小包。也可以让两只娃牵手，做成能拎起来晃一晃的离线网页。

Nunu 用 Python 在本地绘制。安装依赖后，生成作品无需联网、模型密钥或 GPU。

## 做第一只娃

建议使用 Python 3.11 或 3.12。下载并解压后，在含有 `SKILL.md` 的目录打开终端。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/create.py examples/first.json -o output
```

Windows PowerShell 可用 `py -3 -m venv .venv` 创建环境，再用 `.\\.venv\\Scripts\\python.exe` 代替后两行的 `python`。

打开 `output/apricot.png`。想试自己的配色，复制 [first.json](examples/first.json)，改掉 `hair`、`eyes` 和 `out`。重复使用相同文件名时，请换个输出目录，已有作品会保留。

## 五份可改的配方

| 配方 | 这次可以试什么 | 成品 |
| --- | --- | --- |
| [first.json](examples/first.json) | 栗色短绒、琥珀平眼和水手服 | 透明 PNG |
| [lift.json](examples/lift.json) | 双马尾和发束绣，拎起时手脚跟着晃 | GIF 和可拖动 HTML |
| [pair.json](examples/pair.json) | 给两只娃分别选衣服，把牵手换成贴贴或碰头 | 双人 HTML |
| [bags.json](examples/bags.json) | 草莓被小窝、兔耳抽绳袋、带徽章的小书包 | 三张单娃 PNG |
| [clips.json](examples/clips.json) | 哭哭眼镜、毛绒小熊、果冻花夹和饼干小鱼 | 三张单娃 PNG |

```sh
python scripts/create.py examples/lift.json -o output
python scripts/create.py examples/pair.json -o output
python scripts/create.py examples/bags.json -o output
python scripts/create.py examples/clips.json -o output
```

配方可写一个对象或一组对象。扩展名决定输出格式。娃包只支持单只静图。更多表情、眼镜、发夹、发片坐标、衣服叠穿和颜色参数见[完整手册](references/design.md)。

## 作为 Agent Skill 使用

把含有 `SKILL.md` 的整个目录命名为 `nunu`，放入支持 Agent Skills 的客户端所用的技能目录。确保客户端调用的 Python 已安装 [requirements.txt](requirements.txt) 中的依赖。

可以这样描述想做的娃：

> 做一只薄荷色双马尾努努，眼睛像琥珀，穿奶白色针织衫。先给我透明底静图，再配一个能拖动的网页。

[SKILL.md](SKILL.md) 提供独立命令入口。也可以在源码目录直接调用 Python。

```python
import sys
sys.path.insert(0, "scripts")
import nunu

nunu.render("my-doll.png", **(nunu.SILVER | {"outfit": "bear", "mouth": "cat"}))
```

直接调用 `render` 时请自行选择未使用的输出路径。

## 来源和许可

从 xiaoji-workstation 的努努模块独立整理，保留绘制引擎和离线交互模板。

Copyright 2026 wxynora · [Apache-2.0](LICENSE) · [NOTICE](NOTICE)
