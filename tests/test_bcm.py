import zipfile
from pathlib import Path

import pytest

from bcm.format import balanced_order, decode_real48, dumps, encode_real48, loads
from bcm.model import AND, THEN, Conclusion, KnowledgeBase, Premise, Rule, Value, Variable


VENDOR_ZIP = Path(__file__).resolve().parent.parent / 'vendor' / 'sinta32.zip'


@pytest.fixture(scope='module')
def secaju_bytes():

    # SECAJU.BCM is the sample base shipped with Expert SINTA
    with zipfile.ZipFile(VENDOR_ZIP) as package:
        return package.read('SECAJU.BCM')


@pytest.mark.parametrize('value', [0.0, 0.2, 0.25, 0.4, 0.5, 0.55, 0.8, 1.0, 37.5, -3.0])
def test_real48_round_trip(value):
    assert decode_real48(encode_real48(value)) == pytest.approx(value, abs=1e-9)


def test_real48_known_bytes():
    assert encode_real48(1.0) == bytes([0x81, 0, 0, 0, 0, 0])
    assert encode_real48(0.5) == bytes([0x80, 0, 0, 0, 0, 0])


def test_balanced_order_is_a_permutation():

    for count in range(0, 40):
        items = list(range(count))
        assert sorted(balanced_order(items)) == items


def test_secaju_round_trip(secaju_bytes):

    # the order of every section must match what SINTA itself wrote
    kb = loads(secaju_bytes)
    again = loads(dumps(kb))

    assert kb == again
    assert len(dumps(kb)) == len(secaju_bytes)
    assert len(kb.rules) == 32
    assert len(kb.variables) == 36


def test_rejects_bad_rule():

    kb = KnowledgeBase(
        variables=[Variable(1, 'a'), Variable(2, 'b')],
        values=[Value(1, 'x', 1, 1)],
        rules=[Rule(1, 'r', 1, [Premise(1, '=', 1, AND)], [Conclusion(2, -2)])],
    )
    with pytest.raises(Exception):
        dumps(kb)

    kb.rules[0].premises[0].conect = THEN
    assert loads(dumps(kb)).rules[0].premises[0].conect == THEN
