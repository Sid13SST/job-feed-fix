"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _key(j):
    clean = lambda v: " ".join(v.split()).casefold()
    return (clean(j["company"]), clean(j["title"]), clean(normalize_city(j["city"])))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case).
    The first one seen is kept. URL tracking params do not matter because the URL is not part of the key."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean the feed, then filter by city and title text. Newest first.

    city: matched after normalising, so "bangalore" finds Bengaluru posts.
    role_contains: case-insensitive substring of the title.
    fresher_only: keep only posts that accept 0 or 1 years (default True).
    """
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city).casefold()
        out = [j for j in out if j["city"].casefold() == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        out = [j for j in out if q in " ".join(j["title"].split()).casefold()]
    out.sort(key=lambda j: j.get("id", ""))
    out.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return out
