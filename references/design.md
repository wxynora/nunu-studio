# 努努布偶配方手册

示例中的 `kind` 可省略。用 [独立入口](../SKILL.md) 读取 JSON 配方。

out 的后缀决定成品。已有同名文件时请换新名字。

| 后缀 | 成品 |
| --- | --- |
| .png | 透明底正面图，width 调宽度 |
| .gif | 暖白底，拎起再放下，约 2 秒一轮。width 建议 420，action 填 still 则不动 |
| .html | 离线网页，可拖动，也可点按钮拎一下 |

拎起时衣服跟着动：袖子随手臂，裤腿和鞋随腿，裙摆连同围裙自己晃，领结和外套贴在身上。这些不用设置。

先出 PNG 看脸和配色，满意后再用同一份配方出 GIF 或 HTML。只写要改的项，其余用默认。preset 可选 berry 莓红长发、silver 银紫短发。

## 常用选项

| 选项 | 可以填 |
| --- | --- |
| hair、eyes | 十六进制颜色。眼睛选亮一点，上半截固定近黑 |
| skin 肤色 | porcelain 瓷白、fair 白皙（默认）、peach 暖杏、honey 蜜色、tan 小麦、cocoa 可可，或十六进制颜色。腮红跟着肤色变 |
| hair_stitch 发绣 | none 无绣线、soft 同色轻绣（默认）、satin 清晰发束绣。齐刘海在 soft 下留白 |
| thread_color 绣线颜色 | 默认随发色，也可指定十六进制色值，如 #dd93a6 |
| bangs 刘海 | straight 齐、split 分束、side 斜、air 疏、fluffy 碎、curtain 八字中分、m M 字、choppy 狗啃短刘海、veil 遮一只眼、swept 露额头 |
| cut 后发 | long 长、short 短、bob 波波头、wolf 狼尾、wavy 大波浪、curly 羊毛卷、up 全部梳起。不写就自动：扎了头发用 up，否则 long |
| tie 扎发 | none（默认）、twin 双马尾、tufts 两小揪、high 高马尾、low 侧低马尾、bun 丸子头、buns 双丸子、half 半扎小丸子、braids 双麻花辫。发圈跟 accent |
| eye_shape 眼型 | round 圆眼垂尾，flat 平眼浅弧、短垂尾 |
| crease 双眼皮 | auto、arc 长、short 短、parallel 全长、none。都沿上眼线走 |
| brows 眉毛 | auto、arc 弯、straight 平、angled 斜、worried 八字、tiny 粉短眉、pleading 皱眉、none |
| mouth 嘴型 | 见下表 |
| outfit 整套衣服 | 见下表 |
| hat 帽子 | auto 跟着套装，none 不戴，或单独选 bear、bunny、cat、frog、deer、duck、mouse、santa、strawberry |
| pin 发夹 | star、bow、none，或见「眼镜和发夹」。戴帽子时不画 |
| glasses 眼镜 | none（默认）、round、square、cat、heart、half、lower、lower_square、tears，见「眼镜和发夹」 |
| strap 挂绳 | loop 头顶小布环（默认）、none 不要。挂包用的长挂绳：beads 珠串、braid 编织绳、ribbon 缎带蝴蝶结、chain 金属链、clasp 皮带扣。长挂绳默认跟 accent，chain 默认金色，strap_color 单独换颜色。选了长挂绳，画面会往上加高，娃娃大小不变 |
| shoes 鞋 | auto、strap 搭扣鞋、sneaker 运动鞋、socks 条纹袜、paws 毛绒爪、boots 毛边靴 |
| expression 表情 | 名字或颜文字，见下表 |

## 嘴型

| 样子 | 可选 |
| --- | --- |
| 猫猫 | cat 闭着，nyan 张嘴吐舌 |
| 小嘴 | caret 小尖嘴 ^，dot 小短线，speck 一点，tiny 浅笑，smile 微笑，chu 小爱心，triangle 倒三角，kiss 嘟嘴 3 |
| 张嘴 | o，open，beam 开心，laugh 大笑 |
| 俏皮 | fang 虎牙，tongue 吐舌 |
| 不高兴 | pout 撇嘴，flat 一条线，wavy 小波浪，wobble 发抖 |

## 衣服

| outfit | 样子 | 主要配色 |
| --- | --- | --- |
| skirt、shorts | 圆摆短开衫、衬衫、领结，配百褶裙或南瓜短裤 | jacket 开衫，skirt 下装，accent 领结 |
| vest | 圆领衬衫、菱格针织背心、长裤 | jacket 背心，skirt 长裤，accent 菱格 |
| sailor | 水手服 | jacket 领子，skirt 裙子，accent 领巾 |
| hoodie | 卫衣、南瓜短裤 | jacket 卫衣，skirt 短裤 |
| wafuku | 小花祭典短褂、蝴蝶结腰带、南瓜短裤 | jacket 短褂，skirt 短裤，accent 腰带 |
| overalls | 条纹衫、背带裤 | skirt 背带裤 |
| dress、maid | 蓬袖裙，或加围裙 | jacket 裙子，accent 领结 |
| tee | T 恤、南瓜短裤 | jacket T 恤，skirt 短裤 |
| blouse | 荷叶领娃娃衫、阔腿裤 | jacket 上衣，skirt 裤子 |
| varsity | 棒球服、束脚裤 | jacket 外套，skirt 裤子，accent 胸章 |
| duffle | 牛角扣大衣、高领毛衣、束脚裤 | jacket 大衣，skirt 裤子，accent 帽里 |
| cape | 小斗篷、高领毛衣、百褶裙 | jacket 斗篷，skirt 裙子，accent 毛球系带 |
| tiered | 娃娃衫、三层蛋糕裙 | skirt 裙子，accent 领结 |
| jumper | 高领毛衣、背带裙 | skirt 背带裙 |
| slip | 双层吊带裙 | jacket 裙子 |
| qipao | 滚边小旗袍 | jacket 旗袍，accent 盘扣 |
| bear、bunny、cat、frog、deer、duck、mouse | 小熊、兔子、猫猫、青蛙、小鹿、小黄鸭、小老鼠的连体睡衣 | jacket 整身，accent 肚皮 |
| santa | 圣诞帽、毛边外套、靴子 | jacket 外套和帽子，accent 领结 |
| strawberry | 草莓帽、籽点裙 | jacket 裙子和帽子，accent 叶子色领结 |

睡衣、圣诞装和草莓装自带配色，写了颜色就用你写的。hat 可以混搭，例如日常衣服配 `"hat":"santa"`，或睡衣配 `"hat":"none"`。hat_color 单独改帽子颜色。

配色先定一件主角，其余用浅色或同色系。shoe_color 改鞋面，默认跟 jacket；socks 改袜子。

拿到参考图时只取感觉，例如圆脸、垂眼。不要把某个角色的发色、发型、衣服和标志凑齐，也不要照着描线。至少换掉主色、衣服款式和发饰。

## 两只一起

pair 填两只的设计，左边在前，together 选动作。pair 外面写的选项两只共用。

```json
[{"kind":"nunu","out":"together.gif","width":560,"together":"hands","pair":[
  {"hair":"#e8cd92","bangs":"air","cut":"short","outfit":"tee","jacket":"#f3b36b"},
  {"hair":"#9fc3b4","bangs":"fluffy","cut":"short","outfit":"varsity","jacket":"#5d7fae"}
]}]
```

| together | 动作 |
| --- | --- |
| hands | 牵手，手臂会自动对上 |
| cuddle | 贴贴，左边那只默认笑眯眼 |
| bump | 碰头，默认都闭着眼 |

写了 expression 或 lids 就用你写的。贴贴和碰头头顶有颗小爱心，heart 填 false 去掉。两只的画面是横的，PNG 默认宽 1000，GIF 建议 560。拎起时两只一起晃，牵着的手不会松开。网页里拖动也一样。

## 眼镜和发夹

```json
[
  {"kind":"nunu","out":"tears.png","glasses":"tears","brows":"worried","mouth":"wobble","pin":["cherry","ribbon"]},
  {"kind":"nunu","out":"clips.png","glasses":"lower","tear":"both","glasses_color":"#8a5f56",
   "pin":[{"kind":"snap","color":"#9db4d8"},{"kind":"fluff_bear","at":[170,190],"size":1.2,"turn":-20}]}
]
```

| glasses | 样子 |
| --- | --- |
| round、square、cat、heart | 圆框、方框、猫眼框、爱心框 |
| half | 金色上半框，下面一圈细边 |
| lower、lower_square | 只有下半框，圆底或方底 |
| tears 哭哭眼镜 | 黑色圆框，画面右边的镜框鼓出一颗小泪滴 |

tear 让镜框线鼓出泪滴，填 left、right、both 或 none，方向按画面算，除爱心框外都能用。glasses_color 换镜框颜色。镜框跟着 eye 里的眼睛大小和间距走，也能和帽子一起戴。

| pin | 样子 |
| --- | --- |
| fluff_bear、fluff_lamb、fluff_cat、fluff_pig | 毛绒小熊、小羊、奶牛猫、小猪 |
| bar_bunny、bar_chick、bar_lemon | 长条亮面夹，兔子、小鸡、柠檬 |
| jelly_flower、jelly_heart、jelly_drops、orange | 半透明果冻夹，小花、爱心、三支水滴、橙子片 |
| cookie_paw、cookie_fish | 饼干猫爪、饼干小鱼 |
| patch_icecream、patch_candy、patch_cloud | 刺绣贴，冰淇淋、糖果、彩虹云 |
| crochet、gingham、buttons、button_snap | 钩针花、格子花边夹、彩色纽扣、布扣波点夹 |
| snap、pearl、cherry、strawberry、mushroom | 一对 BB 夹、珍珠夹、樱桃、草莓、蘑菇 |
| star、bow、ribbon | 星星、小蝴蝶结、带飘带的大蝴蝶结 |

pin 用数组可以戴几个，依次放在画面右边、左边、右上、左上。想自己摆就写对象：at 是纸样坐标，size 是倍数，turn 是顺时针角度，color 换主色。

## 装进娃包

写 bag 就把努努装进带透明窗的娃包，其余选项照常写。目前只出 PNG，一包一只，默认宽 900。

```json
[
  {"kind":"nunu","out":"nest.png","bag":"nest","hair":"#e8cd92","bangs":"air","cut":"bob","expression":"sleep"},
  {"kind":"nunu","out":"bunny.png","bag":{"kind":"bunny","color":"#c9c3e6","accent":"#e0a24f"},"bangs":"curtain","cut":"wavy"}
]
```

| bag | 样子 | 能换的颜色和配件 |
| --- | --- | --- |
| nest | 荷叶边拱形小窝，枕着枕头盖格子草莓被，衣服会被被子挡住，适合 sleep | color 包身、trim 荷叶边和枕头、accent 蝴蝶结和格子、lining 内衬、chain 链子 |
| bunny | 兔耳抽绳袋，窗边绣小花 | color 包身、trim 花边、accent 抽绳和小花、lining 内衬、inner 耳朵里、chain 链子 |
| backpack | 方形小书包 | color 包身、trim 花边、accent 蝴蝶结和窗边、lining 内衬、edge 填 lace 或 plain、pins 两枚徽章，可选 bear、star、heart |

努努按帽子和头发的大小自动缩放，长马尾和大耳朵帽的边缘可能被窗框挡住一点。包自带链子，strap 不用写。

## 表情

| 颜文字 | 名字 | 样子 |
| --- | --- | --- |
| •ω• | kitty | 豆豆眼猫猫嘴 |
| •^• | sulk | 豆豆眼小尖嘴 |
| •́.•̀ | pitiful | 豆豆眼皱眉 |
| •3• | kiss | 豆豆眼嘟嘴 |
| ≥ᗜ≤ | squeeze | 挤眼大笑 |
| ´ᗜ`♡ | touched | 眯眼感动，飘爱心 |
| ᗜ-ᗜ? | doubt | 半睁眼，飘问号 |
| ಥ_ಥ | teary | 水汪汪，挂一滴泪 |
| >‿< | shy | 挤眼偷笑，飘爱心 |
| @_@、•_•、^_^、-_- | spiral、bean、laugh、sleep | 蚊香眼、豆豆眼、笑眼、睡脸 |

没有颜文字的还有 neutral 默认、wink 眨眼、plead 委屈、grumpy 气鼓鼓、star 星星眼、love 爱心眼。

表情定好后还能单独换一样，例如 `"expression":"laugh","mouth":"cat"`。可以拆开换的有：

- lids 眼睛状态：open、happy、wink、sleep、squeeze、spiral、bean、droop、half、puppy
- sparkle 高光：dot 圆点、star、heart
- blush 腮红：soft、dash、lines、none
- tears 眼泪：true、false
- prop 头边的小绣片：heart、hearts、question、none

## 进阶

默认就能用，下面只在需要时改。坐标按 600×720 的纸样算，成品上方另留了放帽子的空间，所以图上的位置会比纸样低 70。

**眼睛** 写在 eye 里。

| 参数 | 默认 | 作用 |
| --- | --- | --- |
| width、height、spacing、y | 66、76、152、350 | 眼宽、眼高、两眼中心距、高低 |
| lid | 11 | 上眼线粗细，0 为不画 |
| tail、drop | 圆眼 24、39，平眼 24、36 | 眼尾长度、下垂量 |
| arch、tilt | 圆眼 1，平眼 0；tilt 为 0 | 上眼线弧度、眼尾上挑量 |
| fill | 7 | 彩色部分从多低开始 |
| shine | [-2,-15,9.5] | 高光的横移、纵移、半径，null 为不画 |
| crease_gap、crease_width、crease_color | 6.5、2.6、浅红 | 双眼皮离眼线的距离、粗细、颜色 |
| brow_shift、brow_width、brow_color | 0、5、跟发色 | 眉毛下移量、粗细、颜色 |
| ink、stroke、bean_radius | 近黑、10、15 | 眼线色、蚊香眼和挤眼粗细、豆豆眼大小 |

**叠穿** 用 clothes 从内到外列衣片，写了它就不用 outfit。每项填名字，或用对象填 part、color、trim 花边色、pattern 花纹。花纹有 solid、check 格纹、stripe 横条、dots 波点、seeds 籽点。

```json
[{"kind":"nunu","out":"pinafore.png","clothes":[
  {"part":"shirt","sleeve":"puff"},
  {"part":"skirt","color":"#d87f8c","pattern":"dots","pleats":false},
  {"part":"bib","color":"#d87f8c"}
]}]
```

| 衣片 | 另外能调 |
| --- | --- |
| shirt、cardigan、hoodie、wrap、dress、coat、onesie、turtleneck、blouse、varsity、duffle、qipao | sleeve：long、short、puff、wide、none。shirt 的 collar 填 false 去领子，cardigan 的 gap 调开口 |
| tee | print 胸前图案：star、heart、moon、none，也能改 sleeve |
| skirt、tiered、jumper、slip、shorts、pants、wide 阔腿裤、joggers 束脚裤 | hem 改长度。skirt 的 pleats 填 false 变蓬裙，pants 的 cuff 填 false 去掉翻边 |
| vest、apron、cape | hem。vest 的 accent 改菱格颜色，cape、varsity、duffle、qipao 的 accent 改系带、胸章、帽里、盘扣 |
| sailor | scarf 领巾颜色 |
| bib、collar、tie、bow | 只有颜色 |

hem 是纸样里的高度，数字越大越长。腰约 505，鞋面约 590。裙子默认 578，想更短填 565 左右。

**发片刺绣** 想保留大块短绒就用 none。想突出刘海的分束用 satin，线色默认跟随布面。想要撞色线就加 thread_color。绣线随刘海、卷发、丸子和马尾走向变化，叠加的挑染片会盖住底下的线。齐刘海想在两鬓绣线时用 satin。

```json
[{"kind":"nunu","out":"stitched.png","bangs":"side","cut":"wavy","hair":"#a65b72","hair_stitch":"satin","thread_color":"#dd93a6"}]
```

**头发** 刘海、后发、扎发随便搭，马尾和辫子拎起来会自己晃。现成的不合适就自己剪，见下一节。戴动物帽时只留胸前的辫子；圣诞帽和草莓帽下还能露出双马尾，丸子、高马尾和小揪不画。头发默认一整片，真要叠一层或挑染才用 pieces，每片依次填根部横、纵坐标，发尾横、纵坐标，宽度，弯曲量，可选颜色。

```json
[{"kind":"nunu","out":"streak.png","bangs":"air","pieces":[[345,120,251,256,36,28,"#efd0b8"]]}]
```

seed 填别的整数会换一种绒毛纹理，款式不变。

## 自己剪发型

想要新发型时，把 bangs、cut、tie 从名字换成坐标，三样可以只换一样。先想好轮廓再写点，出图看一眼，再挪点。中线 x=300，头顶 y=18，头最宽处左右各 231，眼睛在 x 224 和 376、y 312 到 388，下巴 y=443。

**刘海 bangs** 从左到右写一串点，一高一低交替：高的是剪进去的缺口，低的是发尖。代码把它裁成一整片，尖角自动修圆。第一个点 x 在 140–170，最后一个在 430–460，y 都在 290 左右。缺口越高露的额头越多，最高 160；发尖一般到 300–335，碰到眼线刚好。不要缺口，写 `{"smooth":[[x,y],…]}`，得到一条顺滑的边。

**后发 cut** 只写右半边，x 是离中线的距离，左边自动镜像。

- front 是脸旁垂下的两侧，side 从 [231,210] 开始往下走，ends 从 side 最后一个点开始，一低一高地剪发尾。
- back 是身后那片，ends 最后一个点 x 填 0，y 就是背后的长度，肩在 440，腰在 505，最长 620。
- base 从现成发型改起，可选 bob、wolf、wavy、curly、up，只写想改的部分。ruffle 填 4–10 让整圈边缘变小卷，ears 填 true 露耳朵。

**扎发 tie** 填一个对象，或用数组放几个，数组里也能混用名字。

| 参数 | 作用 |
| --- | --- |
| style | 从现成的改起，例如 `{"style":"twin","width":90,"wave":9}` |
| kind | 从零写时填 tail 马尾、braid 辫子、bun 丸子 |
| at、to | 扎的位置、发尾位置，都是 [离中线的距离, 高度]，左边写负数。丸子只要 at |
| mirror | true 左右各一个 |
| width | 粗细，丸子是直径 |
| curl、rise、wave | 往外鼓、先往上翘、波浪起伏 |
| front | true 搭在胸前，false 垂在身后 |
| knot | 发圈在马尾上的位置，0 到 0.4 |
| color、band | 头发颜色、发圈颜色，band 填 false 不画发圈 |

马尾要像从头发里长出来：at 填在头的边缘往里约 30，用 rise 让它先朝外翘再垂下，knot 调到发圈正好贴着头的边缘。at 写在头外面就会像飘着。身后的马尾到头外侧才看得见，x 别超过 280。

```json
[
  {"kind":"nunu","out":"layered.png","hair":"#7d8fb8",
   "bangs":[[150,290],[166,336],[214,232],[300,322],[330,214],[392,300],[404,280],[438,330],[450,290]],
   "cut":{"front":{"side":[[231,210],[240,280],[226,350]],"ends":[[226,350],[240,404],[196,372],[168,430]]},
          "back":{"side":[[210,220],[226,330],[214,420]],"ends":[[214,420],[232,520],[176,480],[120,560],[60,500],[0,540]]}}},
  {"kind":"nunu","out":"lamb.png","hair":"#d98aa5",
   "bangs":{"smooth":[[150,298],[200,286],[250,262],[300,250],[350,262],[400,286],[450,298]]},
   "cut":{"base":"bob","ruffle":5}},
  {"kind":"nunu","out":"side-braid.png","hair":"#c98f5a","bangs":"side",
   "tie":[{"kind":"braid","at":[96,412],"to":[92,590],"width":54,"front":true},{"kind":"bun","at":[-140,30],"width":70}]}
]
```

剪坏了会直接报哪里不对，例如挡住两只眼、没接上鬓角、超出画面，照着提示挪点即可。
