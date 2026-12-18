# 红果园 · 秋园开放版 1.1.0 | 许可和来源

本项目是独立校园艺术创作。没有学校、地图制作者或采样作者对本项目的背书。项目仅就贡献者有权许可的内容授权。复制和再分发时请保留适用的许可、署名和改动说明。

| 内容 | 许可和证据 |
| --- | --- |
| 项目自编 Python、C++、Shell 和配套软件说明 | [MIT](LICENSE) |
| 项目原创三维布景、程序材质、摄影、动画、静帧、剪辑、乐曲、MIDI、合成音效与放映预览中的原创部分 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| 制作/sources 下的 OSM 地图摘录、地标表、geo 中的地理数据及工程内可提取的衍生地理数据库 | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](LICENSES/ODbL-1.0.txt) |
| 41 个内嵌贴图数据块（含重复实例） | [Poly Haven，CC0](https://polyhaven.com/license)。文件 MD5 与各资产接口返回值一致，详见[贴图核验](制作/sources/贴图核验.csv)及[材质作者](制作/sources/CC0.md) |
| forest.exr | 与 Blender 5.3.1 自带文件相同。Greg Zaal，[Ninomaru Teien](https://polyhaven.com/a/ninomaru_teien)，[随附 CC0 声明](LICENSES/Blender-HDRI.txt) |
| 118 个乐器 WAV | Versilian Studios [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/)，[CC0](LICENSES/VSCO-CC0.txt)。逐个比对 [Git 提交 4403009](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) 中的文件对象，详见[样本清单](制作/sources/VSCO.csv) |
| 中文题字字体 | The Ma Shan Zheng Project Authors，[SIL OFL 1.1](制作/sources/arch/OFL.txt)。外置 TTF 与工程内嵌副本相同，TTF 与 OFL 分别匹配 [Google Fonts 的版本](https://github.com/google/fonts/tree/ff5f6bca9517e1875f133deba6cc680c1212a936/ofl/mashanzheng) 中的 Git 对象 11bbfb9867d70612158229d037e7a5f622bd0e38 和 9e252e1997092670936a7f1d38560973d919f6b0。其余文字使用 Blender 内置字体 |

## 地图与改编

地图数据已裁剪、移除编辑历史与部分联系字段，并按校园坐标系投影。建筑生成器用主校区边界 way 266512538 选取建筑轮廓，以层数标签或估计层数生成体量，窗格、窗台与屋面由程序设计。数据库随源码提供，公开使用衍生数据库须遵守 ODbL，包括适用的同许可共享和提供数据要求。[OSM 署名规则](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines)适用于由地图制作的作品。项目许可不授予商标权、校方名义或其他独立第三方权利。

## 建议署名

> 《红果园 · 秋园开放版》v1.1.0，红果园项目贡献者。原创视听内容 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。

改编时请附上可用的原作链接，说明改动，并保留相应署名。原制作记录中的艺术署名为 GPT 6.3 astra。
