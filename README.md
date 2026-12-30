# Sprite Sheet Lab · 像素图集工坊

纯静态中文 PNG 工具。解压后在目录内运行 `python3 -m http.server 8000 --bind 127.0.0.1`，用新版 Chromium 打开 http://127.0.0.1:8000/ 。无需联网、安装前端依赖或构建。只处理手动选择的文件和程序绘制的像素花园，不上传、不持久化、不自动下载。

## 操作

- **拼接图集**　多选等宽等高 PNG，按文件名自然排序（2 在 10 前），从左到右逐行排放。四边使用相同边距，行列使用相同间隙。末行空位透明。可直接下载或切换到切分模式。
- **切分单格**　选择一张图集，输入格宽、格高、外边距、间隙和从 1 开始的格号，再下载单格。宽度须等于两倍边距加上所有格宽及列间隙，高度同理。测试脚本合成的 atlas.png 使用 4 × 3、边距 1、间隙 2。
- 参数随输入更新。错误保留上次画面，按提示修正。编号过密会隐藏，棋盘格、编号和预览缩放均不影响导出。可用 Tab 导航、空格切换编号、Enter 激活按钮。
- 每次最多 256 张、32 MiB、总计 800 万像素。单边最多 4096 px，输出同限。切分最多 256 格。大图会占用较多内存。

## 像素与兼容性

静态非交错 8 位 RGBA PNG 通过原生压缩流、PNG 逆滤波及逐行复制保留四通道原值。其余浏览器可解码的静态 PNG 经 Canvas 转为 8 位 RGBA，可能发生颜色转换、透明像素 RGB 丢失或舍入。拒绝 APNG。输出不含元数据和色彩配置。需支持 CompressionStream、DecompressionStream 和可异步迭代的 ReadableStream。

## 测试

运行 `node --test` 以及 `python3 tests/browser.py`。后者需 Pillow、Playwright 和 PATH 中的 chromium 或 Playwright 配套 Chromium，会在临时目录生成四张合成 PNG，并使用临时回环服务器。MIT 授权。

## 导出帧坐标 JSON

预览有效时，直接点击「下载帧坐标 JSON」获得 UTF-8 的 `spritesheet.json`。无需先下载 PNG。文件只在本地生成，包含原文件名，不包含路径和图片数据。分享前请检查文件名。

- `version` 为 1。`atlas` 记录图集 name、width、height。拼接时名称为 spritesheet.png，导入图集时沿用文件名。
- `grid` 记录 columns、rows、margin、gap。`frameCount` 等于 frames 数组长度。
- 每帧包含 name、index、row、column、x、y、width、height 和 sourceSize（原帧宽高）。序号和行列从 1 开始。坐标从左上角 (0,0) 起算，向右、向下为正，单位为像素。裁切区域为 [x, x + width) × [y, y + height)。
- 拼接按自然排序后的文件名记录实际帧，直接切分时沿用原布局可保留这些名称。新导入图集或更改切分布局时使用 frame-1.png 等编号。重名时用 index 区分。
- 切分时「JSON 有效帧数」取前 N 格，留空取全部。此设置不限制 PNG 单格下载。透明帧可能是动画的一部分，因此不会依据透明度猜测有效帧数。

## 单帧透明边缘裁剪

切分时可勾选「裁剪单帧透明边缘」，默认关闭。保留所有 alpha 大于零的像素及其最小外接矩形。原图集、预览和 JSON 中的原格坐标与 sourceSize 保持不变。开启时每个有效帧增加 trim 字段：

- x、y 是相对格子左上角的像素偏移，width、height 是下载的 PNG 尺寸。将 PNG 贴到 sourceSize 大小的透明画布的 (trim.x, trim.y) 处即可恢复显示位置。
- 全透明帧标记 empty 为 true，输出左上角 1 × 1 透明像素，偏移为零。裁掉区域的隐藏 RGB 不可恢复，需要完整像素时请关闭裁剪。
- 下载 PNG 与 JSON 时请保持勾选状态一致，确保 JSON 有效帧数覆盖所选格号。
