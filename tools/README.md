# tools

复现本包所需的三个脚本，全部只依赖 Python 3 标准库（`make_icon.py` 额外需要 Pillow）。

| 脚本 | 作用 |
| --- | --- |
| `locres.py` | UE `.locres`（v0–v3）读写库；`python locres.py dump <file>` 打印全部条目，`python locres.py json <in> <out>` 导出 JSON |
| `build_locres.py` | 由 en 的 locres + 译文 TSV 生成 zh-Hans 的 locres；只重写字符串表，条目区逐字节照抄，漏译直接报错 |
| `make_icon.py` | 生成 128×128 的 `Resources/Icon128.png` |

## 依赖

- Python 3.8+（`build_locres.py`、`locres.py` 纯标准库）
- Pillow（仅 `make_icon.py`）
- [repak](https://github.com/trumank/repak) 0.2.x（打包/解包 `.pak`）
- `oo2core_9_win64.dll`——Oodle 压缩库，随游戏与原模组 pak 一起分发，属 Epic 版权，**本仓库不附带**；从原模组 pak 同目录或游戏 `Engine/Binaries/Win64` 里取，放到 `repak.exe` 旁边。

## 一键重建

```powershell
.\tools\build.ps1 -SourcePak "…\FicsitFarming\Content\Paks\Windows\FicsitFarmingFactoryGame-Windows.pak" `
                  -Repak "…\repak.exe" -OodleDir "…\oodle"
```

脚本会：解包原 pak → 找出 en 的 locres → 按 `translations/FicsitFarming.tsv` 生成 zh-Hans → 重新打成覆盖 pak → 用 `repak list` 回读校验挂载点与条目。

## TSV 格式

`序号<TAB>中文`，行首 `#` 为注释，`\n` 表示换行。序号对应 en locres 字符串表的下标，顺序来自原始导出，不要重排。
