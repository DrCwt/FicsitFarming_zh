# Ficsit Farming 简体中文语言包

[Satisfactory](https://www.satisfactorygame.com/) 模组 [Ficsit Farming](https://ficsit.app/mod/FicsitFarming) 的简体中文（`zh-Hans`）语言包，314 条文本全量翻译。

它是一个**独立的覆盖式语言包**：不改动原模组任何文件，运行时用自己的 `.pak` 把 `Content/Localization/FicsitFarming/zh-Hans/FicsitFarming.locres` 顶到原模组目录下。

> **English** — A standalone Simplified Chinese (`zh-Hans`) language pack for the Satisfactory mod Ficsit Farming. It ships its own `.pak` whose mount point points at the mod's localization folder, overriding `zh-Hans/FicsitFarming.locres` at runtime. No file of the original mod is modified. 314 entries, SML 3.12 / game 1.2.6.

## 安装

**方式一：SMM（推荐）** — 本包在 `.uplugin` 里声明了 `FicsitFarming` 依赖，Satisfactory Mod Manager 会自动装好前置，随后启用 `Ficsit Farming 简体中文` 即可。

**方式二：手动**

1. 把 `plugin/` 整个目录复制到
   `…\Satisfactory\FactoryGame\Mods\GameFeatures\FicsitFarming_zh\`
2. 游戏内语言设为 **简体中文**。
3. 卸载：删掉该目录，或在 SMM 里关闭/卸载。

仓库里的 `release/FicsitFarming_zh.zip` 就是上传 SMR 用的成品包（单平台布局，根目录即插件内容）。

## 兼容性

| 项 | 值 |
| --- | --- |
| 游戏 | 1.2.6（CL 520140，Stable） |
| SML | 3.12.x（`GameVersion: ">=520140"`） |
| Ficsit Farming | `^2026.4.4`（本包按 2026.4.4 的英文本导出并翻译） |
| 平台 | Windows |

## 仓库结构

```
plugin/                 # 可直接放进 Mods/GameFeatures 的插件目录
  FicsitFarming_zh.uplugin
  Content/Paks/Windows/FicsitFarming_zhFactoryGame-Windows_P.pak
  Resources/Icon128.png
release/                # 发布产物
  FicsitFarming_zh.zip                 # 上传 SMR 用
  FicsitFarming-loose-zh-Hans.locres   # 未打包的 locres，调试/回退用
translations/FicsitFarming.tsv         # 314 条译文（序号 ←→ 中文，可 PR）
tools/                  # 可复现的构建脚本
docs/AUDIT.md           # 发布审查：逐项核对 + 已知风险
docs/TECH.md            # 实现细节：locres 格式、pak 结构、覆盖为何生效
```

## 自己重建

需要 Python 3、[repak](https://github.com/trumank/repak)，以及原模组 pak 里自带的 Oodle DLL（`oo2core_9_win64.dll`，属 Epic 版权，故本仓库不附带）。

```powershell
# 1) 从原模组 pak 里取出 en 的 locres
repak unpack FicsitFarmingFactoryGame-Windows.pak -o extract
# 2) 生成 zh-Hans 的 locres（只重写字符串表，索引区逐字节照抄）
python tools\build_locres.py extract\Content\Localization\FicsitFarming\en\FicsitFarming.locres translations\FicsitFarming.tsv build\FicsitFarming\zh-Hans.locres
# 3) 打成覆盖 pak（挂载点 = 原模组目录，seed 与版本必须与目标 pak 一致）
repak pack --version V11 --mount-point "../../../FactoryGame/Mods/GameFeatures/FicsitFarming/" --path-hash-seed 2901984855 --compression Oodle build\pak build\FicsitFarming_zhFactoryGame-Windows_P.pak
# 4) 图标
python tools\make_icon.py plugin\Resources\Icon128.png
```

## 已知限制

- 本包**不含任何** `.uasset`，因此没有 `.utoc/.ucas`，也没有 `AssetRegistry.bin`；游戏日志里可能多一行读不到资产注册表，不影响文本。
- 覆盖依赖挂载顺序。已用三重保险：`_P`（UE patch pak，优先级更高）、文件名排序、以及声明 `FicsitFarming` 依赖。若上游某天改挂载方式导致失效，改名让 pak 排在目标之后即可。
- 上游新增文本时，缺失的键会回落到英文原文——不会乱码、不会显示 hash，只是没翻译。跟版本时重新导出 en 表补译 `translations/FicsitFarming.tsv` 即可。

## 许可与致谢

译文以 MIT 发布，见 [LICENSE](LICENSE)。原文与模组内容版权归 Ficsit Farming 作者所有；本仓库只包含译文与打包产物。
