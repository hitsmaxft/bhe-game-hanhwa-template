# 单字体字表

一个项目配置一套运行时字体，在同一清单中记录名称、来源和字模尺寸。第三方字体记录其版本、授权和来源地址。ROM 原生字模由脚本重新提取到 `build/`。

| 文件 | 字段与用法 |
| --- | --- |
| `font.json` | `name`、`source`、`cell_width_px`、`cell_height_px`。描述本目录里的整套字形。 |
| `glyphs.csv` | `glyph_id` 是稳定的字形编号，`unicode` 填实际字符，`advance_px` 是画笔步进，`bitmap` 是相对本目录的字模路径。按钮图形或未知符号可将 `unicode` 留空。复用原生字模时可将 `bitmap` 留空，由游戏适配器按已有映射读取。 |
| `mapping.csv` | `rom_code,glyph_id`，将游戏编码指向字形。编码使用按 ROM 存储顺序的十六进制字节，例如 `80`。一个 ROM 编码对应一个 ID。若多个原生编码指向同一字形，导入器应明确选择主编码。 |
| `glyphs/` | 自制或许可允许提交的点阵。样例每行一个像素行，`#` 表示墨点、`.` 表示背景，按字形 ID 命名。 |

例如 `你 → 0001 → 80`。导入时按 Unicode 查字形 ID 再查 ROM 编码，回读反向查找。打包字库时按同一个 ID 找到字模和步进。保留现有 ID，新增字形使用新编号。控制符由文本适配器管理。

这份模板参考 FFTA 的字符表做法，将字符、编号和原生编码分开记录。实际 FFTA 的编码与样例不同。 [FFTA US 字表说明](https://github.com/ffta-decomp/ffta-us-cn/tree/main/config/charsets/us-cn-v1.1)
