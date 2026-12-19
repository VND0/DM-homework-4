import re
import sys


LITERAL = r"(?:not )?[A-Z]"
CLAUSE = rf"\((?:{LITERAL}(?: or {LITERAL})*)?\)"
CNF = rf"{CLAUSE}(?: and {CLAUSE})*"
STEP = rf"([1-9][0-9]*), ([1-9][0-9]*): ({CLAUSE})"


def parse_clause(text):
    if not re.fullmatch(CLAUSE, text):
        raise ValueError(f"Invalid clause: {text}")

    content = text[1:-1]

    if not content:
        return set()

    return set(content.split(" or "))


def parse_cnf(text):
    if not re.fullmatch(CNF, text):
        raise ValueError(f"Invalid CNF: {text}")

    return [
        parse_clause(clause)
        for clause in text.split(" and ")
    ]


def parse_step(text):
    match = re.fullmatch(STEP, text)

    if match is None:
        raise ValueError(f"Invalid resolution step: {text}")

    n1, n2, result = match.groups()

    return int(n1), int(n2), parse_clause(result)


def negate(literal):
    if literal.startswith("not "):
        return literal[4:]

    return "not " + literal


def check_resolution(first, second, result):
    for literal in first:
        opposite = negate(literal)

        if opposite not in second:
            continue

        resolvent = (
            (first - {literal})
            | (second - {opposite})
        )

        if resolvent == result:
            return True

    return False


def check_proof(filename):
    with open(filename, encoding="utf-8") as file:
        clauses = parse_cnf(file.readline().rstrip("\n"))

        for line in file:
            n1, n2, result = parse_step(line.rstrip("\n"))

            if not (1 <= n1 <= len(clauses)
                    and 1 <= n2 <= len(clauses)):
                print(f"Error: {n1}, {n2}: invalid indices")
                return

            first = clauses[n1 - 1]
            second = clauses[n2 - 1]

            if not check_resolution(first, second, result):
                print(f"Error: {n1}, {n2}: invalid resolution")
                return

            clauses.append(result)

        if clauses[-1]:
            print("Error: the last clause is not empty")
            return

        print("Correct")


if __name__ == "__main__":
    check_proof(sys.argv[1])