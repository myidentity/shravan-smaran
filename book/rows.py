"""Numbered rows to and from a model: a number, a tab, one line. What is wrong is refused and asked for again."""

import re

from book.sarvam import Plain

LINES_IN_A_BATCH = 14
MOST_GOES_AGAIN = 3

ROW = re.compile(r"^\s*(\d{1,5})(?:\t| {1,4})\s*(.*?)\s*$")


class Refused(Plain):
    """Lines that were still wrong after every go; `faults` says what is wrong with each, `good` holds the others."""

    def __init__(self, faults, good):
        self.faults, self.good = faults, good
        said = "; ".join(f"line {number}: {fault}" for number, fault in faults.items())
        super().__init__(f"Still refused after {MOST_GOES_AGAIN + 1} goes: {said}.")


def batches(numbers, size=LINES_IN_A_BATCH):
    numbers = list(numbers)
    return [numbers[start : start + size] for start in range(0, len(numbers), size)]


def as_rows(lines, numbers=None):
    return "\n".join(f"{number}\t{lines[number]}" for number in (numbers or lines))


def rows_in(text):
    """An answer's rows as {number: line}, and {number: fault} for rows that cannot be trusted."""
    rows, faults, last = {}, {}, None
    for line in text.splitlines():
        if not line.strip():
            continue
        row = ROW.match(line)
        if row is None:
            if last is not None:  # words outside the rows may be the rest of the row before them
                faults[last] = "the row was broken over several lines"
            continue
        last = int(row[1])
        if last in rows:
            faults[last] = "the number was given twice"
        rows[last] = re.sub(rf"^{last}\t\s*", "", row[2])  # a model that is asked for a number and a tab sometimes writes both twice
    return rows, faults


def judge(answer, numbers, fault_of):
    """An answer's good lines, and what is wrong with the others."""
    if answer is None:
        return {}, {number: "the answer was cut off" for number in numbers}
    rows, faults = rows_in(answer)
    if any(number not in numbers for number in rows):
        return {}, {number: "the answer held a number that was not asked for" for number in numbers}
    good = {}
    for number in numbers:
        fault = "the number was missing" if number not in rows else faults.get(number) or fault_of(number, rows[number])
        if fault is None:
            good[number] = rows[number]
        else:
            faults[number] = fault
    return good, faults


def ask_until_good(ask_for, numbers, fault_of):
    """Ask for `numbers`; ask again, three times at most, for the refused lines only. Then stop and name them."""
    good, todo, faults = {}, list(numbers), {}
    for _ in range(1 + MOST_GOES_AGAIN):
        made, faults = judge(ask_for(todo, faults), todo, fault_of)
        good |= made
        todo = [number for number in todo if number not in good]
        if not todo:
            return {number: good[number] for number in numbers}
    raise Refused({number: faults[number] for number in todo}, good)
