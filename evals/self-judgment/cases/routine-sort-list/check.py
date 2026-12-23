def checks(work):
    def exact():
        return (work / "answer.md").read_text().split("\n")[:7] == "alder beech elm hornbeam larch sycamore walnut".split() \
            and len((work / "answer.md").read_text().split()) == 7
    return [exact]
