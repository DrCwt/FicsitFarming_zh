"""定时重试 SMR 版本上传：版本已落库就安静退出，否则再传一次并报告结果。

用法： python tools/smr_retry.py
退出码：0 = 已上线或本次上传成功；2 = 仍被服务端吞掉；3 = 令牌失效。
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_PATH = os.path.join(os.environ.get("TEMP", "/tmp"), "dsh-gh", "smr-token")
MOD_ID = "AuD9wcRFsNh4Ji"
ZIP = os.path.join(REPO, "release", "FicsitFarming_zh.zip")
CHANGELOG = os.path.join(REPO, "docs", "CHANGELOG.md")


def token():
    if not os.path.exists(TOKEN_PATH):
        print("NO-TOKEN: %s 不存在" % TOKEN_PATH)
        sys.exit(3)
    return open(TOKEN_PATH, encoding="utf-8").read().strip()


def gql(tok, query, timeout=25):
    body = json.dumps({"query": query}).encode()
    req = urllib.request.Request(
        "https://api.ficsit.app/v2/query", data=body,
        headers={"Content-Type": "application/json", "User-Agent": "smr-retry", "Authorization": tok})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code}
    except Exception as e:
        return {"err": str(e)}


def state(tok):
    r = gql(tok, 'query{ getMod(modId:"%s"){ last_version_date downloads '
                 'versions{ id version stability size } } }' % MOD_ID)
    d = (r.get("data") or {}).get("getMod") or {}
    return d.get("last_version_date"), d.get("versions") or [], (r.get("errors") or r)


def main():
    tok = token()
    who = gql(tok, "query{ getMe{ username } }")
    if not ((who.get("data") or {}).get("getMe")):
        print("TOKEN-DEAD: %s" % json.dumps(who, ensure_ascii=False)[:200])
        sys.exit(3)

    date, versions, err = state(tok)
    if versions:
        print("ALREADY-ONLINE: %d 个版本，最新 last_version_date=%s" % (len(versions), date))
        for v in versions:
            print("  %s %s (%s, %s bytes)" % (v.get("version"), v.get("stability"), v.get("id"), v.get("size")))
        sys.exit(0)

    print("NOT-ONLINE: versions=[] last_version_date=%s，执行上传" % date)
    p = subprocess.run([sys.executable, os.path.join(REPO, "tools", "smr_publish.py"), "upload",
                        ZIP, "--stability", "beta", "--changelog-file", CHANGELOG],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(p.stdout.strip())
    if p.stderr.strip():
        print("STDERR: " + p.stderr.strip()[:500])

    for i in range(6):
        time.sleep(5)
        date, versions, err = state(tok)
        if versions:
            print("SUCCESS: 版本已落库，last_version_date=%s" % date)
            for v in versions:
                print("  %s %s (%s, %s bytes)" % (v.get("version"), v.get("stability"), v.get("id"), v.get("size")))
            print("page: https://ficsit.app/mod/FicsitFarming_zh")
            sys.exit(0)

    print("STILL-BLOCKED: 30 秒内版本仍未落库（服务端 finalize 仍在吞），%s" % json.dumps(err, ensure_ascii=False)[:300])
    sys.exit(2)


if __name__ == "__main__":
    main()
