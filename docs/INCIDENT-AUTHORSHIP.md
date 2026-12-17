# 事故记录：提交者被错误归属到他人账号

- 日期：2026-12-13
- 影响范围：本仓库早期全部提交的作者/提交者字段（树内容未受影响）
- 状态：已修复并推送，仓库内不再保留任何个人邮箱与账号 ID

## 现象

仓库提交列表中出现了账号未识别的提交者：GitHub 将提交归属到一个第三方账号，而非仓库所有者 `DrCwt`。

## 根因

GitHub 的 noreply 邮箱格式为：

```
<用户数字ID>+<登录名>@users.noreply.github.com
```

**归属判定只看数字 ID，登录名部分不参与匹配。**

早期提交使用了手写 noreply 地址，其中的数字 ID 属于第三方账号，于是这批提交被全部记到了他人名下；另有一部分提交沿用了本机全局身份邮箱，表现为未关联作者。

涉及的具体邮箱、数字 ID 与账号名称属于个人信息，不随仓库公开，仅保存在本地备忘。

## 处置

1. 用 `GET https://api.github.com/user` 取真实数字 ID，核对后修正仓库本地身份：

   ```powershell
   git config --local user.name  'DrCwt'
   git config --local user.email '<数字ID>+DrCwt@users.noreply.github.com'
   ```

2. 重写全历史作者/提交者字段（只动元数据，树对象不变）：

   ```powershell
   $env:FILTER_BRANCH_SQUELCH_WARNING='1'
   git filter-branch -f --env-filter 'if [ "$GIT_AUTHOR_EMAIL" = "<错误地址>" ]; then
     export GIT_AUTHOR_NAME="DrCwt";  export GIT_AUTHOR_EMAIL="<正确地址>"
     export GIT_COMMITTER_NAME="DrCwt"; export GIT_COMMITTER_EMAIL="<正确地址>"
   fi' -- --all
   ```

3. 清理重写残留引用并压缩对象：

   ```powershell
   git for-each-ref --format='%(refname)' refs/original | ForEach-Object { git update-ref -d $_ }
   git reflog expire --expire=now --all
   git gc --prune=now -q
   ```

4. 条件强制推送（校验旧 SHA，避免覆盖他人改动）：

   ```powershell
   git push --force-with-lease=main:<旧SHA> https://<token>@github.com/DrCwt/FicsitFarming_zh.git main
   ```

5. 历史重写后标签会指向孤儿提交，用 API 移标签（Release 随之指向新提交，附件保留）：

   ```powershell
   Invoke-RestMethod -Method Patch `
     -Uri 'https://api.github.com/repos/DrCwt/FicsitFarming_zh/git/refs/tags/v1.0.0' `
     -Headers $h -ContentType 'application/json' `
     -Body (@{ sha = $head; force = $true } | ConvertTo-Json -Compress)
   ```

## 验证结果

| 项 | 结果 |
| --- | --- |
| 远端作者去重 | 仅 `DrCwt <noreply>` |
| 每条提交 `author.login` | `DrCwt` |
| 标签 `v1.0.0` | 指向新历史 HEAD |
| Release v1.0.0 | 归属 `DrCwt`，3 个附件完好（zip 27270B、locres 31843B、tsv 10178B） |

## 预防

- 提交前用 `git config --get user.email` 与 `GET /user` 的 `id` 对一遍，noreply 地址按 `<id>+<login>@...` 现场拼接，绝不手写。
- 新建仓库时先设好仓库级 `user.name` / `user.email`，不要依赖可能残留他人身份的本机全局配置。
- 任何历史重写后必须检查标签与 Release 的指向，它们不会跟着分支移动。
- 个人邮箱、账号 ID 等身份信息只记录在本地备忘，不写进仓库文件。
