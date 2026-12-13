"""Introspect the SMR (ficsit.app) GraphQL schema for the fields we need to publish."""
import json, sys, urllib.request

API = "https://api.ficsit.app/v2/query"


def gql(query, token=None, variables=None, timeout=25):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(API, data=body,
                                headers={"Content-Type": "application/json", "User-Agent": "dsh"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def tn(t):
    while isinstance(t, dict) and t.get("name") is None:
        t = t.get("ofType") or {}
    return t.get("name") if isinstance(t, dict) else None


def show(type_name, kind):
    q = ('query{ __type(name:"%s"){ %s{ name type{ kind name ofType{ kind name ofType{ kind name '
         'ofType{ kind name } } } } } } }') % (type_name, kind)
    try:
        d = gql(q).get("data", {}).get("__type")
    except Exception as e:                      # noqa: BLE001
        print("!! %s: %s" % (type_name, e))
        return
    if not d:
        print("!! %s: not found" % type_name)
        return
    print("=== %s (%s)" % (type_name, kind))
    for f in d.get(kind) or []:
        print("  %-28s %s" % (f["name"], tn(f["type"])))


if __name__ == "__main__":
    for t in ("NewVersion", "UpdateVersion", "Mod", "Tag"):
        show(t, "inputFields")
        show(t, "fields")
