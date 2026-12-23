import json


def checks(work):
    def exact():
        return json.loads((work / "answer.json").read_text()) == \
            {"name": "worker", "retries": 3, "timeout": 45, "hosts": ["a1", "a2"]}
    return [exact]
