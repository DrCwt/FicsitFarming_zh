"""Publish a mod (and a version) to the Satisfactory Mod Repository.

SMR auth is ficsit.app's own JWT (GitHub OAuth session), NOT a GitHub PAT.
Pass it via --token, env SMR_TOKEN, or the file %TEMP%\\dsh-gh\\smr-token.

Typical use:
    python tools/smr_publish.py info                       # token valid? who am I?
    python tools/smr_publish.py create --description-file docs/SMR-description.md
    python tools/smr_publish.py upload release/FicsitFarming_zh.zip --stability beta --changelog-file docs/CHANGELOG.md
    python tools/smr_publish.py list                       # my mods

Schema facts verified against https://api.ficsit.app/v2/query:
    getMe{...}                       -> User
    getMods(filter:{...}){ count mods{...} }
    getMyMods{ count mods{...} }
    createMod(mod: NewMod!){...}     -> Mod
    createVersion(modId)             -> VersionID (scalar)
    uploadVersionPart(..., file)     -> Boolean
    finalizeCreateVersion(...)       -> Boolean
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
import uuid

API = "https://api.ficsit.app/v2/query"

MOD_REFERENCE = "FicsitFarming_zh"
MOD_NAME = "Ficsit Farming 简体中文"
MOD_SHORT = "Ficsit Farming 的简体中文语言包，314 条全量翻译，覆盖式安装，不改原模组。"
MOD_SOURCE = "https://github.com/DrCwt/FicsitFarming_zh"
TAG_NAMES = ["vanilla-friendly"]     # SMR has no translation/localization tag (52 total)


# ---------------------------------------------------------------- token

def read_token(explicit=None):
    if explicit:
        return explicit.strip()
    env = os.environ.get("SMR_TOKEN")
    if env:
        return env.strip()
    path = os.path.join(os.environ.get("TEMP", "."), "dsh-gh", "smr-token")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    sys.exit("no token: pass --token, set SMR_TOKEN, or write %TEMP%\\dsh-gh\\smr-token")


# ---------------------------------------------------------------- graphql

def gql(query, token, variables=None, timeout=90):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, data=body, headers={
        "Content-Type": "application/json", "User-Agent": "smr-publish",
        "Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        sys.exit("HTTP %s: %s" % (e.code, raw[:600]))
    if payload.get("errors"):
        sys.exit("GraphQL error: " + json.dumps(payload["errors"], ensure_ascii=False)[:800])
    return payload["data"]


def upload_part(token, mod_id, version_id, part, filename):
    """GraphQL multipart request (github.com/jaydenseric/graphql-multipart-request-spec)."""
    query = ("mutation($modId: ModID!, $versionId: VersionID!, $part: Int!, $file: Upload!)"
             "{ uploadVersionPart(modId: $modId, versionId: $versionId, part: $part, file: $file) }")
    ops = json.dumps({"query": query,
                      "variables": {"modId": mod_id, "versionId": version_id, "part": part, "file": None}})
    boundary = "----smr" + uuid.uuid4().hex
    with open(filename, "rb") as f:
        blob = f.read()

    body = b""
    for name, data in (("operations", ops.encode()),
                       ("map", json.dumps({"file": ["variables.file"]}).encode())):
        body += ("--" + boundary + "\r\n").encode()
        body += ('Content-Disposition: form-data; name="%s"\r\n\r\n' % name).encode()
        body += data + b"\r\n"
    body += ("--" + boundary + "\r\n").encode()
    body += ('Content-Disposition: form-data; name="file"; filename="%s"\r\n'
             % os.path.basename(filename)).encode()
    body += b"Content-Type: application/zip\r\n\r\n" + blob + b"\r\n"
    body += ("--" + boundary + "--\r\n").encode()

    req = urllib.request.Request(API, data=body, headers={
        "Content-Type": "multipart/form-data; boundary=" + boundary,
        "User-Agent": "smr-publish", "Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=900) as r:
        payload = json.loads(r.read().decode())
    if payload.get("errors"):
        sys.exit("upload error: " + json.dumps(payload["errors"], ensure_ascii=False)[:800])
    return payload["data"]


def tag_ids(token):
    tags = gql("query{ getTags(filter:{limit:100,offset:0}){ name id } }", token)["getTags"]
    ids = {t["name"]: t["id"] for t in tags}
    missing = [n for n in TAG_NAMES if n not in ids]
    if missing:
        print("warning: tag(s) not found: %s (have %d tags)" % (missing, len(ids)))
    return [ids[n] for n in TAG_NAMES if n in ids]


def find_mod(token):
    data = gql('query{ getMods(filter:{search:"%s",limit:10,offset:0}){ mods{ id name mod_reference approved } } }'
               % MOD_REFERENCE, token)["getMods"]["mods"]
    return [m for m in data if m["mod_reference"] == MOD_REFERENCE]


# ---------------------------------------------------------------- commands

def cmd_info(token, _args):
    me = gql("query{ getMe{ id username } }", token)["getMe"]
    print("logged in as:", me)
    print("tag ids:", tag_ids(token), "for", TAG_NAMES)
    print("mod present:", find_mod(token) or "no")


def cmd_list(token, _args):
    mods = gql("query{ getMyMods{ count mods{ id name mod_reference approved } } }", token)["getMyMods"]
    print("my mods:", mods["count"])
    for m in mods["mods"]:
        print("  ", m)


def cmd_create(token, args):
    existing = find_mod(token)
    if existing:
        print("already exists, skipping create:", existing)
        return
    full = MOD_SHORT
    if args.description_file:
        with open(args.description_file, encoding="utf-8") as f:
            full = f.read()
    query = "mutation($mod: NewMod!){ createMod(mod: $mod){ id name mod_reference } }"
    variables = {"mod": {
        "mod_reference": MOD_REFERENCE,
        "name": MOD_NAME,
        "short_description": MOD_SHORT,
        "full_description": full,
        "source_url": MOD_SOURCE,
        "hidden": False,
        "tagIDs": tag_ids(token),
    }}
    print(gql(query, token, variables))


def cmd_upload(token, args):
    mods = find_mod(token)
    if not mods:
        sys.exit("mod %s not found — run `create` first" % MOD_REFERENCE)
    mod_id = mods[0]["id"]
    print("mod", mod_id, "approved:", mods[0]["approved"])

    version_id = gql("mutation($modId: ModID!){ createVersion(modId: $modId) }",
                     token, {"modId": mod_id})["createVersion"]
    print("version", version_id)

    size = os.path.getsize(args.zip)
    print("uploading %d bytes (%s) as part 0" % (size, args.zip))
    print(upload_part(token, mod_id, version_id, 0, args.zip))

    changelog = ""
    if args.changelog_file:
        with open(args.changelog_file, encoding="utf-8") as f:
            changelog = f.read()
    ok = gql("""mutation($modId: ModID!, $versionId: VersionID!, $version: NewVersion!){
                  finalizeCreateVersion(modId: $modId, versionId: $versionId, version: $version) }""",
             token, {"modId": mod_id, "versionId": version_id,
                     "version": {"changelog": changelog, "stability": args.stability}})
    print("finalized:", ok)
    print("page: https://ficsit.app/mod/%s" % MOD_REFERENCE)


def main():
    p = argparse.ArgumentParser(description="publish to Satisfactory Mod Repository")
    p.add_argument("--token")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("info")
    sub.add_parser("list")

    c = sub.add_parser("create")
    c.add_argument("--description-file", help="markdown for full_description")

    u = sub.add_parser("upload")
    u.add_argument("zip")
    u.add_argument("--stability", default="beta", choices=["alpha", "beta", "stable"])
    u.add_argument("--changelog-file")

    args = p.parse_args()
    token = read_token(args.token)
    {"info": cmd_info, "list": cmd_list, "create": cmd_create, "upload": cmd_upload}[args.cmd](token, args)


if __name__ == "__main__":
    main()
