"""The two requests that every part of the worker makes: a check, and a writing, also one whose shape is forced."""

import asyncio

import pytest

from tests.stand_in import written
from tests.worker_stand_ins import Sarvam, looks, purse_in
from worker.checks import check, yes_or_no
from worker.writer import write

SHAPE = {"type": "object", "properties": {"en": {"type": "string"}}, "required": ["en"], "additionalProperties": False}


def test_a_check_is_one_request_for_all_its_questions(tmp_path):
    sarvam = Sarvam(checks=[looks(later=0.2)])
    questions = {"later": yes_or_no("Is it later?", "it is.", "it is not."), "told": yes_or_no("Is it told?")}
    answers = asyncio.run(check(sarvam, purse_in(tmp_path), "The lines.", questions))
    assert answers["later"].noul == 0.2
    assert sarvam.asked_to_check[0]["questions"] == {
        "later": {"type": "noul", "instructions": "Is it later?", "criteria": {"true": "it is.", "false": "it is not."}},
        "told": {"type": "noul", "instructions": "Is it told?"},
    }
    assert sarvam.asked_to_check[0]["model"] == "sarvam-prism"


@pytest.mark.parametrize("shape", [None, SHAPE])
def test_a_shape_is_forced_only_where_one_is_given(tmp_path, shape):
    sarvam = Sarvam(writings=[written('{"en": "Yes."}')])
    messages = [{"role": "user", "content": "Write."}]
    assert asyncio.run(write(sarvam, purse_in(tmp_path), messages, most_out=900, shape=shape)) == '{"en": "Yes."}'
    asked = sarvam.asked_to_write[0]
    assert asked["max_tokens"] == 900 and ("response_format" in asked) == (shape is not None)
    if shape:
        assert asked["response_format"]["json_schema"]["schema"] == shape and asked["response_format"]["json_schema"]["strict"]
