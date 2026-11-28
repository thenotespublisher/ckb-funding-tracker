"""Rebuild data/topics.json from the live Discourse API. One command, no keys.

Enumerates both funding categories through the category topic listing
(/c/<slug>/<id>/l/latest.json), following more_topics_url until exhausted.
The listing endpoint is complete and stable; the search endpoint is not
(it reorders mid-pagination and silently drops topics).
"""
import json
import re
import time
import urllib.request

BASE = "https://talk.nervos.org"
CATS = {65: ("community-fund-dao", "dao"), 77: ("spark-program", "spark")}
UA = {"User-Agent": "ckb-funding-tracker/0.1 (+github.com/thenotespublisher/ckb-funding-tracker)"}

SPARK_FUNDED = re.compile(r"项目公示|Announcement for|公示页面")
SPARK_REPORT = re.compile(r"Completion Report|结项报告|总结与心得|post-grant", re.I)
SPARK_META = re.compile(
    r"Annual Report|年度报告|差异浅析|不是什么|小额资助方案|Mini-Grant|Dashboard|"
    r"Spotlight|专访|What Builders|What the Ecosystem|Q1|Q2"
)
DAO_RULES = re.compile(r"Rules and Process|规则和流程|About the CKB Community Fund|willing to back|List of Funded|受资助的提案列表")
DAO_GOV = re.compile(r"voting|Metaforo|Meta-rule|meta-rule|元规则|票数|投票|governance|Governance|公平性|Fairness", re.I)


def get(path):
    req = urllib.request.Request(BASE + path, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def classify(cat, title):
    if cat == 77:
        if SPARK_REPORT.search(title):
            return "report"
        if SPARK_FUNDED.search(title):
            return "funded"
        if "Termination" in title:
            return "terminated"
        if SPARK_META.search(title):
            return "program"
        return "proposal"
    if cat == 65:
        if DAO_RULES.search(title):
            return "program"
        if DAO_GOV.search(title):
            return "governance"
        return "proposal"
    return "other"


def collect(cid, slug):
    """Follow the category listing to exhaustion. Returns full topic dicts."""
    topics, seen = [], set()
    url = f"/c/{slug}/{cid}/l/latest.json?per_page=50"
    while url:
        d = get(url)
        tl = d.get("topic_list", {})
        for t in tl.get("topics", []):
            if t["id"] not in seen:
                seen.add(t["id"])
                topics.append(t)
        raw = tl.get("more_topics_url")
        if not raw:
            break
        path, _, query = raw.partition("?")
        if not path.endswith(".json"):
            path += ".json"
        url = path + ("?" + query if query else "")
        time.sleep(1.0)
    return topics


def main():
    rows = []
    for cat, (slug, track) in CATS.items():
        for t in collect(cat, slug):
            rows.append({
                "id": t["id"],
                "title": t["title"].strip(),
                "url": f"{BASE}/t/{t['slug']}/{t['id']}",
                "date": (t.get("created_at") or "")[:10],
                "posts": t.get("posts_count", 0),
                "track": track,
                "type": classify(cat, t["title"]),
            })
    rows.sort(key=lambda r: r["id"])

    spark = [r for r in rows if r["track"] == "spark"]
    dao = [r for r in rows if r["track"] == "dao"]
    stats = {
        "total": len(rows),
        "spark_proposals": sum(1 for r in spark if r["type"] == "proposal"),
        "spark_funded": sum(1 for r in spark if r["type"] == "funded"),
        "spark_reports": sum(1 for r in spark if r["type"] == "report"),
        "spark_terminated": sum(1 for r in spark if r["type"] == "terminated"),
        "dao_proposals": sum(1 for r in dao if r["type"] == "proposal"),
        "dao_governance": sum(1 for r in dao if r["type"] == "governance"),
        "first_topic_date": rows[0]["date"],
        "last_topic_date": rows[-1]["date"],
    }

    with open("data/topics.json", "w") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    with open("data/stats.json", "w") as f:
        json.dump(stats, f, indent=1)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
