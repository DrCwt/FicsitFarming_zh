# SMR 上传版本卡在 RenameVersionActivity（S3 CopyObject 403 SignatureDoesNotMatch）

## 现象

在 https://ficsit.app/mod/FicsitFarming_zh 上传版本（artifact 27 KB zip，stability=beta），
前端报错，`versions` 始终为 `[]`。

## 错误

```
活动错误（类型：RenameVersionActivity, scheduledEventID 23, startedEventID 24,
          身份码 1@ficsit-app-7559575946-lqsx5@）
 └ 上传修改失败（致命，retryable:false）
    └ 重命名版本失败：复制对象失败
       └ S3 CopyObject → 403 SignatureDoesNotMatch
          RequestID: 6138cb0bdad1e439 / 1ff64ce98d392c19   （两次尝试，两个不同 RequestID）
          HostID:    adeJuGmtYbj5vZXcjblIU= / adXluS2s0bvJvrHcJbvA=
```

## 关键点

- 两次点击「创建」都落在**同一个** activity（scheduledEventID 23），说明队列 job 本身复用了；
  但两次打到 S3 的 RequestID 不同，即请求确实重发了，仍然 403。
- 签名由服务端生成，客户端只上传了 artifact（`uploadVersionPart` 成功，否则不会走到 CopyObject）。
- 结论：worker 的 S3 凭据/配置对 CopyObject 失效（密钥错误、endpoint region 与签名不匹配、或桶策略拒绝），
  与上传文件的格式无关。

## 期望

版本能正常 finalize；若确实是服务端凭据问题，希望确认该 activity（id 23）是否需要清队列后重建。
