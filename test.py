from curl_cffi import requests

# Имитируем Chrome 120
response = requests.get("https://delta.filenetwork.vip/android.html", impersonate="chrome120")
print(response.status_code)