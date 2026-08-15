import requests
import time
from concurrent.futures import ThreadPoolExecutor

url = "http://127.0.0.1:8000/"
total_requests = 100
concurrency = 10

def make_request(request_id):
    start_time = time.time()
    response = requests.get(url)
    end_time = time.time()
    response_time = (end_time - start_time) * 1000  # Convert to milliseconds
    print(f"Request {request_id}: {response.status_code} in {response_time:.2f} ms")
    return response_time

start_time = time.time()
with ThreadPoolExecutor(max_workers=concurrency) as executor:
    executor.map(make_request, range(total_requests))
end_time = time.time()

print(f"Total time taken: {end_time - start_time:.2f} seconds")