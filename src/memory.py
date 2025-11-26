import json
import os

FILE = "memory.json"

def store(topic, summary, insights):
    data = []

    if os.path.exists(FILE):
        data = json.load(open(FILE))

    data.append({
        "topic": topic,
        "summary": summary,
        "insights": insights
    })

    json.dump(data, open(FILE, "w"), indent=4)

def retrieve():
    if not os.path.exists(FILE):
        return []
    return json.load(open(FILE))
