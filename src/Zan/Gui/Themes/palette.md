# 国风皮肤用色

以 [theme.css](theme.css) 为准。换肤面板按 `--preview-colors` 的顺序读取当前皮肤的颜色。七套皮肤沿用旧版的主辅色分工。四套采用亮底，松烟竹影与霁蓝浮塘用中等明度的画布衬托浅色面板，玄漆描金保留深色。器物和文献用于判断底色、光泽与用色面积，故宫资料没有提供屏幕色值。下列数值是本项目使用的 sRGB 色值，同名传统色在不同色谱中有差异。

| 皮肤 | 色彩与材质 | 参考 |
| --- | --- | --- |
| 松烟竹影 | 竹青底由 `#C9DECA` 过渡到 `#9DBFB1`，松墨 `#114937` 用于主操作，进度条末端为竹绿 `#45651F`。卡片保留纵向墨纹。 | [松烟](https://www.dpm.org.cn/lemmas/242158.html)、[墨竹图](https://www.dpm.org.cn/collection/paint/370784.html) |
| 月藤青瓷 | 月白釉面 `#F6FFF9`，青绿 `#105A55` 配藤紫 `#8468A7`。左侧泛白，右侧积釉，控件按下时交换上下缘明暗。 | [龙泉窑](https://www.dpm.org.cn/lemmas/239399.html) |
| 玄漆描金 | 玄黑漆底 `#282530`，暖金 `#F4CE86` 配浅珊瑚红 `#FF947C`，卡片保留内金线，外沿双束流光周期为 6200ms，主按钮上下明暗变化呈现金属光泽。 | [黑漆描金](https://www.dpm.org.cn/lemmas/240002.html) |
| 绢白朱砂 | 绢面 `#FFFBF0` 配朱砂 `#AD261F`，强调色末端转赭红 `#AD421B`。经纬纹只铺卡片。 | [朱砂](https://www.dpm.org.cn/lemmas/245199.html)、[GUSCSS](https://github.com/imoyao/GUSCSS/blob/05b7c5b966f8e32c53c3b346fda3b4a3e92c8d58/_data/all_in_one.json)、[綪茷与顺圣](https://github.com/daodaolee/china-color/blob/e71bb5bed09e7dd45b0c7a6b562acf669211546b/src/global/color.json) |
| 宣纸松墨 | 纸白 `#FFFDF4` 配青黑 `#273332`，朱印 `#B23427` 作小面积点色。卡片用短纤维。 | [宣纸](https://www.dpm.org.cn/lemmas/241508.html)、[绫素白与松烟墨色谱](https://github.com/nevertoday/world-traditional-colors/blob/182fc4ebd2dd121f81b230ddf6f2240e6848744b/assets/data/images.js) |

其他辅助色及交互色结合底色和文字对比度手工调整。卡片用 `--card-material` 指定漆面（lacquer）、釉面（ceramic）、墨纹（ink）、绢丝（silk）、纸纤维（paper）、陶粒（stoneware）或横向拉丝（brushed）。`--glaze-light` 与 `--glaze-shade` 控制迎光面与背光面，漆面内线取 `--specular-rim`。按钮的 `--btn-glint` 随指针移动，按住时落在下沿。自定义背景及半透明面板不叠加纹理。迁移时注意旧版八位颜色使用 AARRGGBB，本版 CSS 使用 RRGGBBAA。

## 兼容皮肤

默认目录展示浅色、极夜、松烟竹影、玄漆描金、绢白朱砂和岩灰。兼容键为 `liquid`、`frosted`、`yueteng`、`shanmo`、`jilan` 和 `xingwu`。霁蓝浮塘用横向天青渐变、霁蓝 `#0F396F` 与荷青 `#087C80`。杏雾岩茶用带细砂和侧光的淡杏陶面、茶红 `#813416` 和琥珀 `#BE7323`。材质参考 [霁蓝釉梅瓶](https://www.dpm.org.cn/collection/ceramic/226972.html)、[武夷茶](https://www.dpm.org.cn/show/262116.html)。原键和中文名仍可用于 `SetTheme`。在应用 CSS 中只添加需要的条目即可重新列出。

```css
[data-theme="jilan"] { --theme-listed: true; }
[data-theme="xingwu"] { --theme-listed: true; }
```
