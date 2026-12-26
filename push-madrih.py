import json, subprocess, sys, time, urllib.request, urllib.parse

DEVICE_CODE = "581cc33500fa4c1b42428a153d7321dc339d7254"
CLIENT_ID = "178c6fc778ccc68e1d6a"

def post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(),
                                 headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

token = None
for i in range(160):
    try:
        res = post("https://github.com/login/oauth/access_token", {
            "client_id": CLIENT_ID,
            "device_code": DEVICE_CODE,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        })
    except Exception as e:
        print("poll retry after error:", e, flush=True)
        time.sleep(5)
        continue
    if "access_token" in res:
        token = res["access_token"]
        break
    err = res.get("error", "")
    if err in ("authorization_pending", "slow_down"):
        time.sleep(6 if err == "slow_down" else 5)
        continue
    print("TOKEN ERROR:", err, res.get("error_description", ""))
    sys.exit(1)

if not token:
    print("NO TOKEN after polling (device code likely expired)")
    sys.exit(1)

print("token received", flush=True)

push_url = f"https://x-access-token:{token}@github.com/ballonahit/ballonahit.github.io.git"
r = subprocess.run(f"git -C ~/workspace/website-standalone push {push_url} main",
                   shell=True, capture_output=True, text=True)
out = (r.stdout + r.stderr).replace(token, "***")
print("PUSH:", out[-500:])
print("exit:", r.returncode)
