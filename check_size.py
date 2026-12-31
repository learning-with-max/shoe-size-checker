import requests

def check_size(handle, size):
    url = f"http://localhost:8080/products/{handle}.js"
    reply = requests.get(url, timeout=5)
    if reply.status_code != 200:
        return None
    shoe = reply.json()
    for variant in shoe["variants"]:
        if variant["title"] == size:
            return variant["available"], shoe["title"], variant["price"] / 100
    return False, shoe["title"], None
