import requests, os, json

WEBHOOK = os.environ["DISCORD_WEBHOOK"]
USERS = [u.strip() for u in os.environ["LC_USERS"].split(",")]
STATE = "seen.json"

QUERY = """
query recentAc($username: String!, $limit: Int) {
  recentAcSubmissionList(username: $username, limit: $limit) {
    id title titleSlug
  }
}"""

try:
    state = json.load(open(STATE))
except Exception:
    state = {}

for user in USERS:
    try:
        r = requests.post(
            "https://leetcode.com/graphql",
            json={"query": QUERY, "variables": {"username": user, "limit": 20}},
            headers={"Referer": "https://leetcode.com"},
            timeout=15,
        )
        r.raise_for_status()
        subs = r.json()["data"]["recentAcSubmissionList"] or []
    except Exception as e:
        print(user, e)
        continue

    ids = [s["id"] for s in subs]
    if user in state:
        for s in reversed(subs):
            if s["id"] not in state[user]:
                requests.post(WEBHOOK, json={
                    "content": f"🔥 **{user}** just solved **{s['title']}**!\n"
                               f"https://leetcode.com/problems/{s['titleSlug']}/"
                })
    state[user] = ids  # first run only records, no spam

json.dump(state, open(STATE, "w"))
