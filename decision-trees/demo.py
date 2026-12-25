"""Learn a label for each combination of two features."""
from tree import Record, build_tree


def main():
    records = [
        Record("pear", ["green", "tall"]),
        Record("apple", ["green"]),
        Record("apple", []),
        Record("banana", ["tall"]),
        Record("pear", ["tall"]),
        Record("banana", ["tall"]),
    ]
    model = build_tree(records, ["green", "tall"])
    assert model.diagnose(["tall"]) == "banana"
    assert model.paths_to_illness("apple") == [[True, False], [False, False]]
    assert model.calculate_success_rate(records) == 5/6
    assert build_tree(records, ["green"]).diagnose([]) == "banana"
    print("Tall fruit without green:", model.diagnose(["tall"]))
    print("Paths to apple:", model.paths_to_illness("apple"))
    print(f"Training accuracy: {model.calculate_success_rate(records):.1%}")


if __name__ == "__main__":
    main()
