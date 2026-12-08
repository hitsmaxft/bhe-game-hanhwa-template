# bhe-game-hanhwa-template

面向 GBA／NDS 的汉化项目骨架，沿用 FFTA decomp 系列把运行时代码、可选改动、挂接和翻译资源分开的做法。在 GitHub 点 **Use this template**，随后让 Agent 阅读 [AGENTS.md](AGENTS.md) 和 [simple-gba](skills/simple-gba/SKILL.md)，从一段能实际回放的对白开始。

```text
src/
  engine/    汉化运行时
  mod/       可选改动
  patches/   挂接和补丁定义
data/
  font/      字表、字宽、新增字形
  text/      译文 CSV
tools/       提取、构建和回读
skills/      Agent 入门指引
```

## FFTA 参考项目

- 查看反编译源码和原生接口。[fftadecomp](https://github.com/ffta-decomp/fftadecomp)
- 查看汉化扩展如何接入反编译构建。[ffta-us-cn](https://github.com/ffta-decomp/ffta-us-cn)
- 查看独立功能如何编译为补丁。[ffta-us-mod-temaplate](https://github.com/ffta-decomp/ffta-us-mod-temaplate)

## 运行合成示例

使用 Python 3.10+，仅需标准库。输入是脚本生成的二进制，使用 [单字体字表](data/font/README.md) 和 [示例译文](data/text/demo.csv)。接入实际游戏时替换读写适配器，并在目标 ROM 上验收。

```sh
python3 tools/demo.py fixture build/demo/source.bin
python3 tools/demo.py export build/demo/source.bin build/demo/text.csv
python3 tools/demo.py build build/demo/source.bin data/text/demo.csv build/demo/translated.bin
python3 tools/demo.py readback build/demo/translated.bin build/demo/readback.csv
```
