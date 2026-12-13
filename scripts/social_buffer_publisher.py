import requests
import json
import os
import sys

# Add scripts directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from task_notifier import notify_task_success, notify_task_error

from buffer_config import BUFFER_TOKEN
THREADS_CHANNEL_ID = "6aff0425ece6dfde5f1f2b33"
INSTAGRAM_CHANNEL_ID = "6aff03ffece6dfde5f1f28e5"

def query_buffer(gql: str):
    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json"
    }
    r = requests.post("https://api.buffer.com", headers=headers, json={"query": gql}, timeout=15)
    return r.json()

def test_query():
    q = """
    query {
      channel(input: { id: "%s" }) {
        id
        service
        name
      }
    }
    """ % THREADS_CHANNEL_ID
    res = query_buffer(q)
    print("Buffer Channel Response:", res)

if __name__ == "__main__":
    test_query()
