# SMR 建页与首发清单

目标页面：https://ficsit.app/new-mod

## 0. 卡在哪：SMR 不认 GitHub 令牌

已实测（`https://api.ficsit.app/v2/query`）：

```
mutation { createMod(...) }  with  Authorization: Bearer <GitHub PAT>
→ {"errors":[{"message":"user not logged in"}]}
```

ficsit.app 用的是它自己的 GitHub OAuth 会话（JWT），跟 GitHub 的 PAT 是两套东西。所以要么你在浏览器里点一下表单（30 秒），要么把 ficsit 的 JWT 给我一次，我用 `tools/smr_publish.py` 全程脚本化（建页 + 上传 + finalize 一步到位）。

## 1. 表单字段（照抄）

| 字段 | 值 |
| --- | --- |
| Mod Reference | `FicsitFarming_zh` |
| Name | `Ficsit Farming 简体中文` |
| Short description | `Ficsit Farming 的简体中文语言包，314 条全量翻译，覆盖式安装，不改原模组。` |
| Source URL | `https://github.com/DrCwt/FicsitFarming_zh` |
| Tags | `vanilla-friendly`（SMR 的 52 个标签里没有 translation / localization 类目） |

Logo：上传 `plugin/Resources/Icon128.png`（128×128，SMR 会自己缩放）。

## 2. Full description（Markdown，直接粘）

```markdown
**Ficsit Farming 的简体中文语言包** —— 314 条文本全量翻译，独立 `zh-Hans` 语言资源。

## 它是什么

一个覆盖式语言包：自带 `.pak`，挂载点指向 Ficsit Farming 的语言目录，运行时顶掉 `zh-Hans/FicsitFarming.locres`。**不修改原模组任何文件**，卸载即恢复英文。

## 安装

- 用 SMM 安装即可（本模组已声明 `FicsitFarming` 依赖，会自动装前置）
- 或手动把 `FicsitFarming_zh` 目录放进 `FactoryGame/Mods/GameFeatures/`
- 游戏内语言设为 **简体中文**

## 兼容性

| 项 | 值 |
| --- | --- |
| 游戏 | 1.2.6（CL 520140） |
| SML | 3.12.x |
| Ficsit Farming | 2026.4.4 起 |

## 已知限制

- 上游新增文本时，未翻译的条目会回落到英文原文（不会乱码）
- 依赖挂载顺序；已用 `_P` patch 后缀 + 文件名排序 + 依赖声明三重保证

源码与构建脚本：https://github.com/DrCwt/FicsitFarming_zh
```

## 2.5 必填：人工智能使用描述 / 网络使用描述

SMR 把这两个披露放在 **Mod 级**（不是版本级），字段为空时版本表单会报必填：

```
Mod.ai_use_disclosure     : AIUseDisclosureInfo { disclosure_type: AIUseDisclosureType, message: String }
Mod.network_use_disclosure: String
AIUseDisclosureType = no_ai_usage | ai_usage | runtime_ai_usage
```

选 **`ai_usage`**（开发阶段使用 AI，运行时不用），message 填：

```
Translation strings were drafted with a large language model (DeepSeek) and then
reviewed and corrected by hand against the in-game UI. The plugin distribution
itself is a generated .locres language file packaged with repak; no code is
executed beyond SML loading the pak. No AI is involved at runtime — the mod only
swaps text and makes no network requests.
```

网络使用描述填：

```
This mod makes no network requests. It only ships a local .locres language file.
```

## 3. 建完页面后：发版本

页面右侧 `New Version`：

| 字段 | 值 |
| --- | --- |
| Artifact | `release/FicsitFarming_zh.zip` |
| Stability | `beta`（先用 beta 试一轮，确认游戏内文本变了再改 stable） |
| Changelog | 见下 |

```markdown
首个版本：314 条文本全量汉化。

- 游戏 1.2.6 / SML 3.12 / Ficsit Farming 2026.4.4
- 覆盖式语言包，不改原模组文件
```

发布后 SMR 会审核（人工），通过后 `https://ficsit.app/mod/FicsitFarming_zh` 可访问。

## 4. 如果 SMR 报归档结构不对

SMR 期望的 zip 布局来自 Alpakit。若提示 `invalid archive` / `no plugin found`：

1. 解包 `FicsitFarming_zh.zip`，把内容包进一层 `Windows/` 目录（`Windows/FicsitFarming_zh.uplugin` …）再打包；
2. 若仍不行，改成 `<ModReference>/<platform>/` 两层。

两种包裹方式都保留在 `release/` 里备用即可，最终以 SMR 接受的那个为准。

## 5. JWT 路线（可选，一次搞定以后所有版本）

1. 浏览器打开 https://ficsit.app 并确认已登录；
2. F12 → Application → Local Storage → `https://ficsit.app`，找存 JWT 的键（通常是 `jwt` / `token` / `Authorization`），复制值；
3. 在会话里粘给我，或自己写进 `%TEMP%\dsh-gh\smr-token`；
4. 我跑 `python tools/smr_publish.py` 完成建页 + 上传 + finalize，之后每次更新也只跑一条命令。
