import csv
import time
import requests

BASE_URL = "https://cybercor.org"
TIMEOUT = 10

DEFAULT_HEADERS = {
    "User-Agent": "WebLab-Student"
}


def fetch(url: str, timeout: int = TIMEOUT):
    time.sleep(1)

    return requests.get(
        url,
        timeout=timeout,
        headers=DEFAULT_HEADERS
    )


def get_status(url: str) -> int:
    return fetch(url).status_code


def get_title(html: str) -> str:
    lower = html.lower()
    start = lower.find("<title>")

    if start == -1:
        return "Titlu negasit"

    start += len("<title>")
    end = lower.find("</title>", start)

    if end == -1:
        return "Titlu negasit"

    return html[start:end].strip()


def security_headers(url: str, response=None) -> dict:
    names = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy"
    ]

    if response is None:
        response = fetch(url)

    results = {}

    for name in names:
        results[name] = name in response.headers

    return results


def score_headers(results: dict) -> str:
    return f"{sum(results.values())}/{len(results)}"


def check_paths(base: str, paths: list) -> dict:
    results = {}

    for path in paths:
        try:
            results[path] = get_status(base.rstrip("/") + path)
        except requests.RequestException:
            results[path] = None

    return results


def save_csv(results: dict, filename="results.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow(["Path", "Status"])

        for path, status in results.items():
            writer.writerow([path, status])

    return filename


def site_report(url: str):
    response = fetch(url)
    response.raise_for_status()

    title = get_title(response.text)
    headers = security_headers(url, response=response)

    print("URL:", response.url)
    print("Status:", response.status_code)
    print("Titlu:", title)
    print("Server:", response.headers.get("Server", "Lipseste"))
    print("Content-Type:", response.headers.get("Content-Type"))
    print("Timp de raspuns:", response.elapsed.total_seconds())
    print("Dimensiune:", len(response.content), "bytes")

    for name, value in headers.items():
        print(name, ":", value)

    print("Scor securitate:", score_headers(headers))

    results = check_paths(
        url,
        ["/", "/robots.txt", "/sitemap.xml"]
    )

    for path, status in results.items():
        print(path, status)

    print("Fisier CSV:", save_csv(results))