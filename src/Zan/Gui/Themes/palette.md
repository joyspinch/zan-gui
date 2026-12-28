# 国风皮肤用色

以 [theme.css](theme.css) 为准。换肤面板按 `--preview-colors` 的顺序读取当前皮肤的颜色。松烟、青瓷两组从提供的六色色卡采样，其余为界面配色。器物和文献用于判断底色、光泽与用色面积，故宫资料没有提供屏幕色值。下列数值是本项目使用的 sRGB 色值，同名传统色在不同色谱中有差异。

| 皮肤 | 色彩与材质 | 参考 |
| --- | --- | --- |
| 松烟竹影 | 米白 `#FDFBF7`、松花绿 `#AAC890`、竹青 `#7FA37A`、竹影青 `#5E7F6A`、苍苔 `#3F5A4A`、松烟墨 `#2E3535`。墨底横向分深浅，竹色强调操作。 | [松烟](https://www.dpm.org.cn/lemmas/242158.html)、[墨竹图](https://www.dpm.org.cn/collection/paint/370784.html) |
| 月藤青瓷 | 月白 `#EEF3EF`、瓷白 `#DDE7E1`、粉青 `#B7D0C4`、藤青 `#7F9E8C`、藤影 `#5A7668`、墨青 `#33443E`。不透明底，边缘积色。主按钮加深至 `#38594A` 以便读字。 | [龙泉窑](https://www.dpm.org.cn/lemmas/239399.html) |
| 玄漆描金 | 漆底 `#101113`，主操作用淡金 `#D8BF90`，悬停转浅金 `#EEDBB6`，按下收至暗金 `#B69A6E`。最亮的反光沿按钮内缘移动。 | [黑漆描金](https://www.dpm.org.cn/lemmas/240002.html) |
| 绢白朱砂 | 绫素白 `#F8F3E6` 配朱砂 `#B84B48`。色谱另收 `#FF461F`，为保证白字可读性选较深的一项。悬停用綪茷，按下用顺圣。 | [朱砂](https://www.dpm.org.cn/lemmas/245199.html)、[GUSCSS](https://github.com/imoyao/GUSCSS/blob/05b7c5b966f8e32c53c3b346fda3b4a3e92c8d58/_data/all_in_one.json)、[綪茷与顺圣](https://github.com/daodaolee/china-color/blob/e71bb5bed09e7dd45b0c7a6b562acf669211546b/src/global/color.json) |
| 宣纸松墨 | 暖纸面 `#FFFEF9`，主操作用松烟墨 `#3B3A3E`，石涅 `#686A67` 过渡，朱色点在标签和按下细边。 | [宣纸](https://www.dpm.org.cn/lemmas/241508.html)、[绫素白与松烟墨色谱](https://github.com/nevertoday/world-traditional-colors/blob/182fc4ebd2dd121f81b230ddf6f2240e6848744b/assets/data/images.js) |

其他辅助色及交互色结合底色和文字对比度手工调整。旧版皮肤提供了墨、釉、漆、绢、纸的材质分工。迁移时注意旧版八位颜色使用 AARRGGBB，本版 CSS 使用 RRGGBBAA。

## 兼容皮肤

默认目录收起了霁蓝浮塘（与琉璃近似）、杏雾岩茶（与绢白朱砂近似）和岩灰（与浅色近似）。前两者的材质参考 [霁蓝釉梅瓶](https://www.dpm.org.cn/collection/ceramic/226972.html)、[武夷茶](https://www.dpm.org.cn/show/262116.html)。原键和中文名仍可用于 `SetTheme`。在应用 CSS 中只添加需要的条目即可重新列出。

```css
[data-theme="jilan"] { --theme-listed: true; }
[data-theme="xingwu"] { --theme-listed: true; }
[data-theme="slate"] { --theme-listed: true; }
```
