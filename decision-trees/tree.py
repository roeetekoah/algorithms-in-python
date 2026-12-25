import math

NO_RECORDS_MSG = "No records found"

POSITIVE_CHILD_VAL = True
NEGATIVE_CHILD_VAL = False
FIRST_SYMPTOM = 0

POSITIVE = 1
NEGATIVE = 0

class Node:
    __BINARY_TREE_VIOLATION = "You can't set only one child in a binary tree"

    def __init__(self, data, positive_child=None, negative_child=None):
        if (positive_child is None) != (negative_child is None):
            raise AttributeError(Node.__BINARY_TREE_VIOLATION)

        self.data = data
        self.positive_child = positive_child
        self.negative_child = negative_child

    @staticmethod
    def create_leaf(data):
        return Node(data)

    @property
    def leaf(self):
        if self.positive_child is not None or self.negative_child is not None:
            return False

        return True

    def set_children(self, positive_child, negative_child):
        if positive_child is None or negative_child is None:
            raise AttributeError(Node.__BINARY_TREE_VIOLATION)

        self.positive_child = positive_child
        self.negative_child = negative_child


class Record:
    NOT_A_RECORD_MSG = "None Record type"

    def __init__(self, illness, symptoms):
        self.illness = illness
        self.symptoms = symptoms

    @classmethod
    def get_max(cls, records):
        max_illness = (None, -math.inf)
        for record_count in Record.count_records(records).items():
            if record_count[1] <= max_illness[1]:
                continue

            max_illness = record_count

        return max_illness[0]

    @classmethod
    def count_records(cls, records):
        records_count = {}

        for record in records:
            if record.illness not in records_count.keys():
                records_count[record.illness] = 1
                continue

            records_count[record.illness] += 1

        return records_count


def parse_data(filepath):
    """Each nonempty row starts with a label and lists its active features."""
    with open(filepath, encoding="utf-8") as rows:
        return [Record(label, features) for label, *features in
                (row.split() for row in rows if row.strip())]


class Diagnoser:
    def __init__(self, root: Node):
        self.root = root

    def diagnose(self, symptoms):
        def diagnose_helper(node: Node):
            if node.leaf:
                return node.data

            if node.data in symptoms:
                return diagnose_helper(node.positive_child)

            return diagnose_helper(node.negative_child)

        return diagnose_helper(self.root)

    @classmethod
    def empty_diagnoser(cls):
        return Diagnoser(Node(None))

    def calculate_success_rate(self, records):
        if len(records) == 0:
            raise ValueError(NO_RECORDS_MSG)

        success_cases = 0
        for record in records:
            if self.diagnose(record.symptoms) != record.illness:
                continue

            success_cases += 1

        return success_cases / len(records)

    def all_illnesses(self):
        illnesses = {}

        def count_illness(illness):
            if illness in illnesses:
                illnesses[illness] += 1
                return

            illnesses[illness] = 1

        def traverse_tree(node):
            if node.leaf:
                count_illness(node.data)
                return

            traverse_tree(node.positive_child)
            traverse_tree(node.negative_child)

        traverse_tree(self.root)
        return sorted(illnesses.keys(), key=lambda illness: illnesses[illness], reverse=True)

    def paths_to_illness(self, illness):
        paths = []

        def walk(node, path):
            if node.leaf:
                if node.data == illness:
                    paths.append(path)
                return
            walk(node.positive_child, path + [POSITIVE_CHILD_VAL])
            walk(node.negative_child, path + [NEGATIVE_CHILD_VAL])

        if self.root is not None:
            walk(self.root, [])
        return paths


def symptoms_match(record, positives, negatives):
    return ((positives == record.symptoms
            or all([True if symptom in record.symptoms else False for symptom in positives]))
            and (not negatives or all([False if symptom in record.symptoms else True for symptom in negatives])))


def match_diagnosis(record, positives, negatives):
    if symptoms_match(record, positives, negatives):
        return True

    return False


def get_max_illness(illness_dict):
    max_illness = (None, 0)
    for illness in illness_dict.items():
        if illness[1] <= max_illness[1]:
            continue

        max_illness = illness

    return max_illness[0]


def set_symptom_illnesses(node, records, positives, negatives, sympt):
    illnesses = {POSITIVE: {}, NEGATIVE: {}}

    for record in records:
        if not isinstance(record, Record):
            raise TypeError(Record.NOT_A_RECORD_MSG)

        illness = record.illness
        if illness not in illnesses[POSITIVE]:
            illnesses[POSITIVE][illness] = 0
            illnesses[NEGATIVE][illness] = 0

        if match_diagnosis(record, positives + [sympt], negatives):
            illnesses[POSITIVE][illness] += 1
        elif match_diagnosis(record, positives, negatives + [sympt]):
            illnesses[NEGATIVE][illness] += 1

    max_positive_illness = get_max_illness(illnesses[POSITIVE])
    node.positive_child = Node.create_leaf(max_positive_illness)

    max_negative_illness = get_max_illness(illnesses[NEGATIVE])
    node.negative_child = Node.create_leaf(max_negative_illness)


def build_tree(records, symptoms):
    if len(symptoms) == 0 and len(records) == 0:
        return Diagnoser.empty_diagnoser()

    if len(symptoms) <= 0:
        max_illness = Node(Record.get_max(records))
        return Diagnoser(max_illness)

    def rec_build_tree(node, node_symptom, positives, negatives):
        if node_symptom >= len(symptoms) - 1:
            sympt = symptoms[node_symptom]
            set_symptom_illnesses(node, records, positives, negatives, sympt)
            return

        sympt = symptoms[node_symptom]
        if not isinstance(sympt, str):
            raise TypeError("symptom must be a string")

        next_sympt = symptoms[node_symptom + 1]

        node.negative_child = Node(next_sympt)
        rec_build_tree(node.negative_child, node_symptom + 1, positives, negatives + [sympt])

        node.positive_child = Node(next_sympt)
        rec_build_tree(node.positive_child, node_symptom + 1, positives + [sympt], negatives)

        return

    first_symptom = symptoms[FIRST_SYMPTOM]
    tree_root = Node(first_symptom)

    rec_build_tree(tree_root, FIRST_SYMPTOM, [], [])

    return Diagnoser(tree_root)
