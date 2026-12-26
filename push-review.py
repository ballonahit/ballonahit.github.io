import json, subprocess, sys, time, urllib.request, urllib.parse

DEVICE_CODE = "11c88d5d915c3b98940b14d261e273f9ecba36c2"
CLIENT_ID = "178c6fc778ccc68e1d6a"

def post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(),
                                 headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

token = None
for i in range(30):
    res = post("https://github.com/login/oauth/access_token", {
        "client_id": CLIENT_ID,
        "device_code": DEVICE_CODE,
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
    })
    if "access_token" in res:
        token = res["access_token"]
        break
    err = res.get("error", "")
    if err == "authorization_pending":
        time.sleep(5)
        continue
    print("TOKEN ERROR:", err, res.get("error_description", ""))
    sys.exit(1)

if not token:
    print("NO TOKEN after polling")
    sys.exit(1)

print("token received")

def run(cmd, **kw):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)

r = run("git -C ~/workspace/website-standalone add index.html && "
        "git -C ~/workspace/website-standalone commit -m 'Add Shira Lerner 5-star review' ")
print(r.stdout[-500:], r.stderr[-300:])

push_url = f"https://x-access-token:{token}@github.com/ballonahit/ballonahit.github.io.git"
r = run(f"git -C ~/workspace/website-standalone push {push_url} main")
out = (r.stdout + r.stderr).replace(token, "***")
print("PUSH:", out[-500:])
print("exit:", r.returncode)
