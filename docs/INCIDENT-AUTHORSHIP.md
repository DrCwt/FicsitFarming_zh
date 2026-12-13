# 事故记录：提交者被错误归属到他人账号

- 日期：2026-12-13
- 影响范围：本仓库全部 9 个提交的作者/提交者字段（代码内容、树对象、二进制附件均未受影响）
- 状态：已修复并推送；GitHub Contributors 侧栏的统计缓存待其自行刷新

## 现象

仓库提交列表中出现了账号未识别的提交者：GitHub 将提交归属到 `jhern80`（2018 年注册的第三方账号），而非仓库所有者 `DrCwt`。

## 根因

GitHub 的 noreply 邮箱格式为：

```
<用户数字ID>+<登录名>@users.noreply.github.com
```

**归属判定只看数字 ID，登录名部分不参与匹配。**

本次提交使用的地址是手写的 `<ID>+DrCwt@users.noreply.github.com`，其中数字 `<ID>` 属于第三方账号 `jhern80`，而 `DrCwt` 的实际数字 ID 是 `<ID>`。于是 GitHub 把 9 个提交全部记到了 `jhern80` 名下。

补充：仓库早期提交还混入了本机全局身份 `Cwt <<REDACTED_EMAIL>>`，该邮箱未绑定 GitHub 账号，表现为无头像的未关联作者。

## 处置

1. 取得真实数字 ID：`GET https://api.github.com/user` → `login=DrCwt, id=<ID>`。
2. 修正仓库本地身份：

   ```powershell
   git config --local user.name  'DrCwt'
   git config --local user.email '<ID>+DrCwt@users.noreply.github.com'
   ```

3. 重写全历史作者/提交者字段（只动元数据，树对象不变）：

   ```powershell
   $env:FILTER_BRANCH_SQUELCH_WARNING='1'
   git filter-branch -f --env-filter 'if [ "$GIT_AUTHOR_EMAIL" = "<ID>+DrCwt@users.noreply.github.com" ]; then
     export GIT_AUTHOR_NAME="DrCwt";  export GIT_AUTHOR_EMAIL="<ID>+DrCwt@users.noreply.github.com"
     export GIT_COMMITTER_NAME="DrCwt"; export GIT_COMMITTER_EMAIL="<ID>+DrCwt@users.noreply.github.com"
   fi' -- --all
   ```

4. 清理重写残留引用并压缩对象：

   ```powershell
   git for-each-ref --format='%(refname)' refs/original | ForEach-Object { git update-ref -d $_ }
   git reflog expire --expire=now --all
   git gc --prune=now -q
   ```

5. 条件强制推送（校验旧 SHA，避免覆盖他人改动）：

   ```powershell
   git push --force-with-lease=main:<旧SHA> https://<token>@github.com/DrCwt/FicsitFarming_zh.git main
   ```

6. 历史重写后标签会指向孤儿提交，用 API 移标签（Release 随之指向新提交，附件保留）：

   ```powershell
   Invoke-RestMethod -Method Patch `
     -Uri 'https://api.github.com/repos/DrCwt/FicsitFarming_zh/git/refs/tags/v1.0.0' `
     -Headers $h -ContentType 'application/json' `
     -Body (@{ sha = $head; force = $true } | ConvertTo-Json -Compress)
   ```

## 验证结果

| 项 | 结果 |
| --- | --- |
| 远端提交数 | 9 |
| 远端作者去重 | `DrCwt <<ID>+DrCwt@users.noreply.github.com>` |
| 每条提交 `author.login` | `DrCwt` |
| 标签 `v1.0.0` | 指向新历史 HEAD |
| Release v1.0.0 | 归属 `DrCwt`，3 个附件完好（zip 27270B、locres 31843B、tsv 10178B） |
| Contributors 侧栏 | 仍显示 `jhern80(9)`，GitHub 统计缓存，需等待重算 |

## 预防

- 提交前用 `git config --get user.email` 与 `GET /user` 的 `id` 对一遍，noreply 地址按 `<id>+<login>@...` 现场拼接，绝不手写。
- 新建仓库时先设好仓库级 `user.name` / `user.email`，不要依赖可能残留他人身份的本机全局配置。
- 任何历史重写后必须检查标签与 Release 的指向，它们不会跟着分支移动。
