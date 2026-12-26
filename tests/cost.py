"""What a live measure costs, reckoned before anything is sent: by the lines that the models are given at her place in the book. The more she has read, the more each question costs."""

from book.prices import conversations_cost, prism_cost

LETTERS_A_TOKEN = 3.4  # of the English lines, measured: twelve questions about line 300 (`tests.written --set 5`) cost Rs 1.65, and are reckoned here at 1.88
BESIDE_THE_LINES = 7300  # letters: the instruction, who is who, the sheet about the book and the shelf
AN_ANSWER, A_TRANSLATION = 60, 600  # tokens: what comes back; what goes in when it is put into her language


def of_a_request(night, line):
    """The rupees of (writing an answer, one check), each with every line up to this one."""
    tokens = (sum(len(text) + 1 for text in night.up_to(line, "en").values()) + BESIDE_THE_LINES) / LETTERS_A_TOKEN
    return conversations_cost(tokens, AN_ANSWER), prism_cost(tokens)


def of_questions(night, asked):
    """(what is usual, the most), in rupees, of questions in writing that are about the story. `asked`: [(her line, her language)]."""
    usual = most = 0.0
    for line, language in asked:
        write, check = of_a_request(night, line)
        into = 0.0 if language == "en" else conversations_cost(A_TRANSLATION, AN_ANSWER) + check
        usual += write + 2 * check + 2 * check + into  # the question, the proof, and which line stands under it: there each line goes in twice
        most += 2 * write + 3 * check + 2 * check + 2 * into  # written once more, proved once more by its first sentence, put into the language twice
    return usual, most
