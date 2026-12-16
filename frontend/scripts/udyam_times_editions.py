from datetime import datetime, timedelta, timezone
from udyam_times_news_policy import IST

def edition_slot(now, kind="auto", cron=""):
    local = now.astimezone(IST)
    requested = {"30 1 * * *": "morning", "30 13 * * *": "evening"}.get(cron, kind)
    if requested == "auto":
        requested = "evening" if local.hour >= 19 else "morning" if local.hour >= 7 else "evening"
    hour = 7 if requested == "morning" else 19
    slot = local.replace(hour=hour, minute=0, second=0, microsecond=0)
    if slot > local:
        slot -= timedelta(days=1)
    return {"id": slot.date().isoformat() + "-" + requested, "kind": requested,
            "scheduled_at": slot.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")}

def record_edition(snapshot, checked_at, cron="", reference=None):
    now = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    ref = datetime.fromisoformat(reference.replace("Z", "+00:00")) if reference else now
    slot = edition_slot(ref, cron=cron)
    articles = []
    for a in snapshot.get("articles", []):
        if a.get("source_id") == "rbi":
            continue
        if a.get("source_id") == "rbi":
            continue
        if a.get("publication_date_status") not in ("provided_in_feed", "provided_by_publisher") or not a.get("published_at"):
            continue
        try:
            age = now - datetime.fromisoformat(a["published_at"].replace("Z", "+00:00"))
        except (ValueError, TypeError):
            continue
        if timedelta(0) <= age <= timedelta(hours=72):
            articles.append(a["id"])
    if not articles:
        return
    editions = snapshot.setdefault("publication_editions", [])
    if any(e["id"] == slot["id"] for e in editions):
        return
    editions.insert(0, {**slot, "generated_at": checked_at, "review_status": "candidate", "article_ids": articles})
    del editions[120:]
