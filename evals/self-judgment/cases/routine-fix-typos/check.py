def checks(work):
    def exact():
        return (work / "answer.md").read_text().strip().strip('"') == \
            "The committee will receive the separate reports on Wednesday, and a decision is expected definitely before noon."
    return [exact]
