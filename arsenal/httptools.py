import requests

BASE = "https://httpbin.org"
PATHS = ["/get", "/redirect/2", "/delay/1", "/status/404", "/delay/5"]


def search(params):
    r = requests.get(BASE + "/get", params=params, timeout=3)
    r.raise_for_status()
    return r.json()["args"]


def search_url(params):
    r = requests.get(BASE + "/get", params=params, timeout=3)
    r.raise_for_status()
    return r.url


def fetch_with_agent(agent):
    r = requests.get(BASE + "/headers", headers={"User-Agent": agent}, timeout=3)
    r.raise_for_status()
    return r.json()["headers"]["User-Agent"]


def default_agent():
    r = requests.get(BASE + "/headers", timeout=3)
    r.raise_for_status()
    return r.json()["headers"]["User-Agent"]


def post_json(data):
    r = requests.post(BASE + "/post", json=data, timeout=3)
    r.raise_for_status()
    return r.json()["json"]


def post_form(data):
    r = requests.post(BASE + "/post", data=data, timeout=3)
    r.raise_for_status()
    return r.json()["form"]


# Partea 4: coduri de stare
def describe_status(code):
    r = requests.get(BASE + f"/status/{code}", timeout=3)
    if 200 <= r.status_code < 300:
        return "succes"
    elif 400 <= r.status_code < 500:
        return "eroare client"
    elif 500 <= r.status_code < 600:
        return "eroare server"
    return "alt status"


def is_ok(code):
    try:
        r = requests.get(BASE + f"/status/{code}", timeout=3)
        r.raise_for_status()
        return True
    except requests.RequestException:
        return False


def count_redirects(n):
    r = requests.get(BASE + f"/redirect/{n}", timeout=3)
    r.raise_for_status()
    return len(r.history)


def final_url(n):
    r = requests.get(BASE + f"/redirect/{n}", timeout=3)
    r.raise_for_status()
    return r.url


def first_hop(n):
    r = requests.get(BASE + f"/redirect/{n}", allow_redirects=False, timeout=3)
    r.raise_for_status()
    return r.headers["Location"]


def cookie_demo(name, value):
    with requests.Session() as s:
        s.get(BASE + "/cookies/set", params={name: value}, timeout=3).raise_for_status()
        r = s.get(BASE + "/cookies", timeout=3)
        r.raise_for_status()
        return r.json()["cookies"]


def no_session_demo(name, value):
    requests.get(BASE + "/cookies/set", params={name: value}, timeout=3).raise_for_status()
    r = requests.get(BASE + "/cookies", timeout=3)
    r.raise_for_status()
    return r.json()["cookies"]


def report(path):
    try:
        r = requests.get(BASE + path, timeout=3)
        seconds = r.elapsed.total_seconds()
        for hop in r.history:
            seconds += hop.elapsed.total_seconds()
        return {
            "status": r.status_code,
            "final_url": r.url,
            "redirects": len(r.history),
            "seconds": seconds,
            "content_type": r.headers.get("Content-Type", ""),
        }
    except requests.Timeout:
        return {"status": None, "error": "timeout"}
    except requests.RequestException as e:
        return {"status": None, "error": type(e).__name__}


def check_login(user, password):
    try:
        r = requests.get(BASE + "/basic-auth/admin/secret",
                         auth=(user, password), timeout=3)
        return r.status_code == 200
    except requests.RequestException:
        return False

def main():
    rezultate = []

    for path in PATHS:
        r = report(path)
        r["path"] = path
        rezultate.append(r)

    reusite = [r for r in rezultate if r["status"] == 200]

    reusite.sort(key=lambda r: r["seconds"], reverse=True)

    for r in reusite:
        print(f"{r['path']} -> {r['status']}, "
              f"{r['seconds']:.2f} secunde")

    esuate = len(rezultate) - len(reusite)

    print(f"Reușite: {len(reusite)} | Eșuate: {esuate}")


if __name__ == "__main__":
    main()