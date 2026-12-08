# bhe-game-hanhwa-template

面向 GBA／NDS 的轻量文本汉化模板。把它作为新仓库起点，用一小段原生对白贯通定位、字库识别、翻译、导入和回读，再扩到其他场景。

- [AGENTS.md](AGENTS.md) 说明目录、输入和验收约定。
- [simple-gba](skills/simple-gba/SKILL.md) 提供分析与实现步骤。在仓库里可直接让 Agent 阅读它，或把整个 Skill 文件夹放入已配置的技能目录。
- [data/demo](data/demo/) 提供原创建材的 UTF-8 CSV 和小字表。[tools/demo.py](tools/demo.py) 演示固定槽的导入与回读。

使用 Python 3.10+，仅需标准库。

```sh
python3 tools/demo.py fixture build/demo/source.bin
python3 tools/demo.py export build/demo/source.bin build/demo/text.csv
python3 tools/demo.py build build/demo/source.bin data/demo/text.csv build/demo/translated.bin
python3 tools/demo.py readback build/demo/translated.bin build/demo/readback.csv
```

示例采用合成二进制与自定义字形码。接入实际游戏时，替换记录定位、编解码、字宽与存储适配器，并从目标 ROM 刷新证据。游戏专用提取和模拟器验证入口随项目补充。
