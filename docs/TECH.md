# 实现细节

## 1. 为什么要「覆盖」而不是「继承」

SML 的语言资源按目录名解析：`Content/Localization/<Target>/<Culture>/<Target>.locres`，其中 `<Target>` 必须是**跨所有已装模组唯一**的 LocalizationTarget 名。本包想在 Ficsit Farming 已存在的 `FicsitFarming` 这个 target 下提供 `zh-Hans`，只有两条路：

- 用同名 target `FicsitFarming` —— 与 SML 的「target 全局唯一」约束冲突，装上去就是重名。
- 不声明 target，自己提供一个 pak，把挂载点指向原模组目录，用同名文件覆盖 —— **本包选的路线**。

覆盖能否生效只取决于一件事：本包的 pak 比原模组的 pak **后**挂载。

## 2. pak 结构

```
mount point : ../../../FactoryGame/Mods/GameFeatures/FicsitFarming/
version     : V11
seed        : 0xACF8C657  (十进制 2901984855，与目标 pak 完全一致)
压缩        : Oodle
entries     : Content/Localization/FicsitFarming/zh-Hans/FicsitFarming.locres
```

`_P` 后缀是 UE 的 patch pak 标记：引擎对 `*_P.pak` 单独处理，挂载优先级高于普通 pak。这是覆盖的第一道保险，另外两道是文件名排序（`FicsitFarming_zh…` 排在 `FicsitFarmingFactoryGame…` 之后，因为 `'_'` > `'F'`）和在 `.uplugin` 里声明 `FicsitFarming` 依赖（SML 先加载依赖）。

### 挂载点为什么会被尊重

11 个在售 mod 的 pak 挂载点都是 `../../../FactoryGame/Mods/GameFeatures/<Ref>/`，而 pak 内条目是相对挂载点的裸路径（`AssetRegistry.bin`、`Content/Localization/...`）。如果引擎把挂载点强制改成项目根 `../../../`，这些路径会解析到项目根下，所有 mod 内容都会失效——而它们全都能正常加载。所以引擎用的是 pak 里记录的挂载点字段，而不是硬编码的根。本包正是利用这一点把挂载点指到别的模组目录。

## 3. locres 格式与「只重写字符串表」

UE 的 locres v3 布局：

```
magic[16] | version:u8 | strTableOffset:i64 | entryCount:i32
entries[entryCount]: namespace:FString, key:FString, hash:u32, strIndex:i32
@strTableOffset: strCount:i32, strings[strCount]: FString
```

翻译时**整块拷贝 en 文件的头部与条目区**（到 `strTableOffset` 为止，本模组为 22445 字节），只重建后面的字符串表：条目里的 `strIndex` 保持不变，把每个索引对应的字符串换成中文即可。这样 key、hash、索引一个字节都不会漂，翻译漏项会在构建时直接报错（`build_locres.py` 检查每个索引都有译文）。

FString 编码规则：ASCII 走 `len` 正数 + 单字节串，非 ASCII 走 `-len` 负数 + UTF-16LE（含结尾两字节 `\x00\x00`）。

产物 31843 字节，回读校验与 pak 内条目 SHA256 一致。

## 4. 图标

SML 的 `UModIconStorage::LoadModIcon` 从 `<Plugin>/Resources/Icon128.png` 读图标；缺文件会 `UE_LOG(Error, "Failed to load icon for plugin %s at file %s: %s")` 并在模组管理界面显示空白。`tools/make_icon.py` 用 Pillow 生成 128×128 深灰圆角底 + 橙色齿环 + 白色「汉」。

## 5. uplugin 关键字段

| 字段 | 值 | 原因 |
| --- | --- | --- |
| `Version` | 1 | 必须等于 `SemVersion` 主版本号 |
| `VersionName` | 1.0.0 | 必须等于 `SemVersion` |
| `SemVersion` | 1.0.0 | 主版本 ≥ 1，否则 SMR 不收 |
| `GameVersion` | `>=520140` | 当前 SML / 游戏 1.2.6 |
| `Installed` | false | 发布包不能带 true，SMM 安装时自己写 |
| `GameFeature` | true | 装进 `Mods/GameFeatures`，与 SS_Mod、FicsitFarming 一致 |
| `CanContainContent` | true | 否则 pak 不会被当内容挂载 |
| `Plugins` | SML `^3.12.0`、FicsitFarming `^2026.4.4`，均 `Enabled: true` | 缺 `Enabled` 会让游戏直接起不来 |
