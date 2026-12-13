# 发布审查：dist/FicsitFarming_zh 能否作为正式 mod 发布

审查基准：SML 3.12.1（`SML-Windows.zip` 实测）、已装 11 个 SMR 在售 mod 的真实结构、官方文档 `Releasing A Mod` / `Uploading your Mod to SMR`、SML 源码（ModLoadingLibrary.cpp / ModContentRegistry.cpp）。

## 结论

可以作为独立 mod 安装并被 SML 正常加载；但**不是** Alpakit 直接产出的标准 mod，属于「覆盖式语言包」，上传 SMR 前必须如实声明依赖与覆盖行为。

## 逐项核对

| 检查项 | 要求（来源） | 当前状态 |
| --- | --- | --- |
| 目录名 = mod reference = uplugin 名 | Mod Reference 规则 / 所有在售 mod | ✅ `FicsitFarming_zh` 三处一致 |
| `Version` = SemVersion 主版本号 | 文档 Releasing A Mod | ✅ 1 / 1.0.0 |
| `VersionName` = `SemVersion` | 同上 | ✅ 1.0.0 |
| `SemVersion` 合法 semver 且主版本 ≥1 | SML 会解析失败即报错 | ✅ 1.0.0 |
| 必须列 SML 依赖且 `Enabled: true`（漏 `Enabled` 会导致游戏启动失败） | 文档明确警告 | ✅ `SML ^3.12.0` |
| 依赖 FicsitFarming 用合法 semver range | SMM 靠它自动装依赖 | ✅ `^2026.4.4`（= 当前安装版本） |
| `GameVersion` 下限 | SML 运行时校验，不匹配拒绝启动 | ✅ `>=520140`（= 当前 SML/游戏） |
| `GameFeature: true` | 决定装进 Mods 还是 Mods/GameFeatures | ✅ true（与 SS_Mod / FicsitFarming 一致） |
| `Installed` | 发布包应为 false，SMM 装完自己改 | ✅ 已从 true 改 false |
| `CanContainContent: true` | 无此字段 mod 的 pak 不会被当内容挂 | ✅ |
| `Modules` | 纯内容 mod 不写 | ✅ 未写（同 SS_Mod） |
| `LocalizationTargets` | target 名必须全模组唯一 | ✅ 未声明（覆盖路线不需要，也不该占用同名 target） |
| `Resources/Icon128.png` | SML `UModIconStorage::LoadModIcon` 从 `<Mod>/Resources/Icon128.png` 读，缺了报 Error 且图标空白 | ✅ 新做了 128×128 图标 |
| pak 命名 | 生态惯例 `<Ref>FactoryGame-<Platform>.pak` | ✅ `FicsitFarming_zhFactoryGame-Windows_P.pak`（`_P` = UE patch pak，挂载优先级更高） |
| pak 版本 / seed / 挂载点 | 与目标 mod 同 V11、seed `0xACF8C657` | ✅ 三者一致 |
| pak 内部路径 | 挂载点相对路径 `Content/Localization/...` | ✅ 已回读校验 |
| 上传文件 | SMR 收 zip；单平台包内容在 zip 根（对照 `SML-Windows.zip`） | ✅ `dist/FicsitFarming_zh.zip` |

## 三个必须知道的风险

1. **没有 `AssetRegistry.bin`**。真实 mod 的 pak 里都带一个（引擎扫描资产用）。本包零 `.uasset`，缺它只会让资产扫描日志报一行读不到注册表，不影响文本。**不要**拿 FicsitFarming 的 AssetRegistry.bin 塞进来，那会把它的资产路径按本 mod 命名空间重复注册。
2. **依赖挂载顺序**。覆盖能生效的前提是本 pak 比目标 mod 的 pak 后挂载。已用三重保险：`_P` 补丁名（UE 对 patch pak 单独后挂载）、名字排序（`FicsitFarming_zh…` 排在 `FicsitFarmingFactoryGame…` 之后，`'_'`>`'F'`）、声明依赖 FicsitFarming（SML 先加载依赖）。
3. **上游更新会让新条目回落英文**。FicsitFarming 以后新增文本时，本包仍是 314 条，缺的键会退回英文原文——不会报错、不会显示乱码或 hash。跟版本时重新导出 en 表补译即可。

## 已用证据证明「挂载点会被引擎尊重」

11 个在售 mod 的 pak 挂载点都是 `../../../FactoryGame/Mods/GameFeatures/<Ref>/`，而 repak 列出的条目是相对该挂载点的裸路径（如 `AssetRegistry.bin`）。若引擎把挂载点强制改成项目根 `../../../`，这些路径会解析到项目根下、mod 内容全部失效；而它们全都能正常加载 ⇒ 引擎用的是 pak 内记录的挂载点 ⇒ 本包把挂载点指向 FicsitFarming 目录的写法有效。

## 上传 SMR 前还差的两步（人工）

1. 在 ficsit.app 建 mod 页，Mod Reference 填 `FicsitFarming_zh`（建了就不能改），图标可在页面上单独上传。
2. `New Version` 上传 `dist/FicsitFarming_zh.zip`，Compatibility 标 Stable/Experimental 为 Works。
