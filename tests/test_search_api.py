import io, json
from jobfeed.feed import load, search, fresher_feed
from jobfeed.api import app

JOBS = load()

def call(qs):
    out = {}
    def sr(status, headers): out["status"] = status
    body = b"".join(app({"PATH_INFO": "/jobs", "REQUEST_METHOD": "GET", "QUERY_STRING": qs}, sr))
    return out["status"], json.loads(body)

def test_search_city_alias_and_role():
    r = search(JOBS, city="bangalore", role_contains="analyst")
    assert r and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in r)

def test_search_newest_first_and_fresher_only():
    r = search(JOBS)
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert len(r) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) > len(r)

def test_no_duplicates_in_feed():
    keys = [(j["company"].lower(), j["title"].lower(), j["city"].lower()) for j in search(JOBS, fresher_only=False)]
    assert len(keys) == len(set(keys))

def test_endpoint():
    status, data = call("city=Pune&q=analyst")
    assert status.startswith("200")
    assert data == search(JOBS, city="Pune", role_contains="analyst")
    assert call("")[1] == search(JOBS)
