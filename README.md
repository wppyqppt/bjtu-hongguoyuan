# 红果园 · 秋园开放版

北京交通大学校园秋景的 Blender 摄影与配乐工程。沿着路口和教学楼进入阅览室、轨道实验室与运动场，最后回到明湖。29 个取景，90 秒，24 fps。

![林荫路，开放版摄影帧 3169](docs/avenue.png)

[分镜帧表](素材/摄影与剪辑.csv) · [许可与署名](NOTICE.md) · [贴图核验](制作/sources/贴图核验.csv) · [乐器采样核验](制作/sources/VSCO.csv)

## 获取工程

下载源码并将同版本附件 `hongguoyuan-v1.1.0-project.zip` 解压至本文件所在目录，合并同名目录。也可直接使用该附件，里面包含与仓库一致的源码。请使用支持 UTF-8 中文名的解压工具。附件目录可执行 `shasum -a 256 -c SHA256SUMS.txt`。单独观看静帧预览请打开 `hongguoyuan-v1.1.0-gallery.mp4`。

用 Blender 5.3.1 打开「红果园.blend」，保留同级的「素材」和「制作」目录。

| 场景 | 用法 |
| --- | --- |
| 01 摄影 | 3576 帧母时间线。可修改模型、材质、摄影和动画。以帧表中的取景为准，其他历史机位可能指向已拆除的布景 |
| 05 静帧放映 | 29 张新渲染的 960 × 540 样片，交叉淡化，叠加新题字和三轨声音。默认打开。发布的 MP4 是这条时间线的 1080p 输出 |
| 06 动态摄影 | 29 条场景片段直接调用 01，修改三维场景可以在此重新渲染。整片计算量较大 |

## 运行

以下命令在 macOS 工程根目录运行。源码 ZIP 如丢失执行权限，先运行 `chmod +x 制作/work.sh`。脚本会查找 Blender，也可以用环境变量 `BLENDER_BIN` 指定绝对路径。

```sh
./制作/work.sh "$PWD/红果园.blend" --python-exit-code 1 -P "$PWD/制作/check_project.py"
./制作/work.sh "$PWD/红果园.blend" --python-exit-code 1 -P "$PWD/制作/export.py"
```

第二条命令需要 FFmpeg，建议留出 16 GB 临时空间，输出在「输出」目录。默认导出 05。追加 `-- --live` 可导出 06，追加 `-- --live --test` 仅试前 12 帧。

补拍和重新混音需要 uv 和 Python 3.12，补拍还需要 Clang 和 FFmpeg。首次运行可能联网安装依赖。

```sh
uv run --python 3.12 --with-requirements 制作/requirements.txt python 制作/pickup.py 5 --frame 510 --proof
(cd 制作 && uv run --python 3.12 --with-requirements requirements.txt python 配乐工程/时间线/sound.py)
```

补拍输出到「输出/补拍」。重混输出到「制作/配乐工程/时间线」，重复运行会更新该处的生成文件。试听后可自行替换「素材/声音」中同名分轨。05 的静帧需单独更新。

## 版本变更

本版拆除旧西区建筑外壳、纪念雕塑、校徽标牌、原礼堂与未核实的贴图，使用 [open_campus.py](制作/open_campus.py) 重新生成 71 栋主校区建筑。楼层与立面含艺术推演，不适合导航、测绘或施工。未沿用旧成片、原始 MOV、题字图序列、原混音或现场采样。环境与拟音由 [foley.py](制作/foley.py) 合成，乐器使用已核验的 VSCO 样本。

「制作/建模源码」保留部分制作期程序供研究，部分步骤依赖已删除的中间文件，无法一键复建全部布景。继续创作请从随附主工程开始。[cut_open.py](制作/cut_open.py) 会重置两条剪辑时间线，仅在工作副本中使用。

代码 MIT，原创视听内容 CC BY 4.0。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。其他素材及例外详见 [NOTICE](NOTICE.md)。
