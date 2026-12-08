import time
import requests

BASE_URL = "https://cybercor.org"
TIMEOUT = 10


def fetch(url: str, timeout: int = 10):
    time.sleep(1)
    return requests.get(url, timeout=timeout)


def get_status(url: str) -> int:
    return fetch(url).status_code


def fetch_timeout(url: str, timeout: int = 10):
    return fetch(url, timeout=timeout)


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


def show_docstring():
    help(get_title)


def check_type_hints():
    try:
        return get_status(123)
    except (requests.RequestException, TypeError, ValueError):
        return None


def page_exists(url: str) -> bool:
    try:
        response = fetch(url)
        return response.ok
    except requests.RequestException:
        return False


def check_paths(base: str, paths: list) -> dict:
    results = {}

    for path in paths:
        try:
            results[path] = get_status(base.rstrip("/") + path)
        except requests.RequestException:
            results[path] = None

    return results


def get_header(url: str, name: str, default="Lipseste"):
    response = fetch(url)
    return response.headers.get(name, default)


def security_headers(url: str) -> dict:
    names = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy"
    ]

    response = fetch(url)
    results = {}

    for name in names:
        results[name] = name in response.headers

    return results


def score_headers(results: dict) -> str:
    return f"{sum(results.values())}/{len(results)}"


def fetch_robots(base: str):
    try:
        response = fetch(base.rstrip("/") + "/robots.txt")
        response.raise_for_status()
        return response.text
    except requests.RequestException:
        return None


def disallowed_paths(robots_text) -> list:
    if robots_text is None:
        return []

    paths = []

    for line in robots_text.splitlines():
        line = line.split("#", 1)[0].strip()

        if line.lower().startswith("disallow:"):
            path = line.split(":", 1)[1].strip()

            if path:
                paths.append(path)

    return paths


def response_times(*urls: str) -> dict:
    results = {}

    for url in urls:
        try:
            response = fetch(url)
            results[url] = response.elapsed.total_seconds()
        except requests.RequestException:
            results[url] = None

    return results


def log(message: str, **details):
    result = message

    for key, value in details.items():
        result += f" | {key}={value}"

    print(result)


def safe_call(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except (requests.RequestException, TypeError, ValueError) as e:
        print(e)
        return None


if __name__ == "__main__":
    print(safe_call(get_status, BASE_URL))

    paths = ["/", "/robots.txt", "/sitemap.xml"]

    for path, status in check_paths(BASE_URL, paths).items():
        print(path, status)

    response = safe_call(fetch, BASE_URL)

    if response is not None:
        print(response.status_code)
        print(get_title(response.text))

    response = safe_call(fetch_timeout, BASE_URL, 10)

    if response is not None:
        print(response.status_code)

    show_docstring()

    print(check_type_hints())
    print(page_exists(BASE_URL + "/this-page-does-not-exist"))

    print(safe_call(get_header, BASE_URL, "Content-Type"))

    headers = safe_call(security_headers, BASE_URL)

    if headers is not None:
        print(headers)
        print(score_headers(headers))

    robots = fetch_robots(BASE_URL)
    print(disallowed_paths(robots))

    print(response_times(BASE_URL, BASE_URL + "/robots.txt"))

    log("Verificare finalizata", site=BASE_URL)