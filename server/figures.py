"""Which figure somebody of a club has on every page: a number from 0 to 11, `people.colour`. It is theirs for good, and nobody else of the club has the same."""

FIGURES = 12  # so many are drawn (page/js/together/figures.js)


def free(people):
    """The figures that nobody of these has, in their order."""
    taken = {person.colour % FIGURES for person in people}
    return [figure for figure in range(FIGURES) if figure not in taken]


def figure_for(people, wanted=0, without_a_place=()):
    """The one that somebody has asked for, or the next one after it that is free. `without_a_place`: those whose place somebody else may have (`Moves`): only when
    every figure stands somewhere is one of theirs given."""
    left = free(people) or free([person for person in people if person.id not in without_a_place])
    if not left:
        return len(people)
    wanted = wanted if type(wanted) is int else 0
    return min(left, key=lambda figure: (figure - wanted) % FIGURES)
