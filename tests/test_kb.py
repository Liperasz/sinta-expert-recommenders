import json
from pathlib import Path

import pytest

from bcm.format import dumps, loads
from kb import celebrities, titles
from kb.schema import check_celebrity, check_title


DATA = Path(__file__).resolve().parent.parent / 'data'


def load_items(name):

    path = DATA / name
    if not path.exists():
        pytest.skip(f'{name} not generated yet')

    return json.loads(path.read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def celebrity_kb():
    return celebrities.build(load_items('celebrities.json'), 'test')


@pytest.fixture(scope='module')
def title_kb():
    return titles.build(load_items('titles.json'), 'test')


def var_code(kb, name):
    return next(v.code for v in kb.variables if v.name == name)


def test_items_are_valid():

    for item in load_items('celebrities.json'):
        assert check_celebrity(item) == [], item['name']
    for item in load_items('titles.json'):
        assert check_title(item) == [], item['title']


@pytest.mark.parametrize('kb_name', ['celebrity_kb', 'title_kb'])
def test_structure(kb_name, request):

    kb = request.getfixturevalue(kb_name)
    values = {v.code: v for v in kb.values}
    asked = {q.var_code for q in kb.questions}
    concluded = {c.var_code for r in kb.rules for c in r.conclusions}
    used = {p.var_code for r in kb.rules for p in r.premises}

    # every premise and conclusion points to a value of its own variable
    for rule in kb.rules:
        for p in rule.premises:
            assert values[p.val_code].var_code == p.var_code, rule.name
        for c in rule.conclusions:
            assert values[c.val_code].var_code == c.var_code, rule.name
            assert 0 < c.cnf <= 1

    # every question is used by some rule, and every premise can be asked or derived
    assert asked <= used
    assert used <= asked | concluded

    # every recommendation can be reached by at least one rule
    target = kb.targets[0].var_code
    target_values = {v.code for v in kb.values if v.var_code == target}
    reached = {c.val_code for r in kb.rules for c in r.conclusions if c.var_code == target}
    assert target_values == reached


@pytest.mark.parametrize('kb_name', ['celebrity_kb', 'title_kb'])
def test_round_trip(kb_name, request):

    kb = request.getfixturevalue(kb_name)
    data = dumps(kb)

    assert dumps(loads(data)) == data


def test_title_rules_check_age_rating(title_kb):

    target = var_code(title_kb, titles.TARGET)
    rating = var_code(title_kb, 'classificação adequada')

    for rule in title_kb.rules:
        if any(c.var_code == target for c in rule.conclusions):
            assert any(p.var_code == rating for p in rule.premises), rule.name


def test_celebrity_rules_check_type(celebrity_kb):

    target = var_code(celebrity_kb, celebrities.TARGET)
    kind = var_code(celebrity_kb, 'tipo de celebridade')

    for rule in celebrity_kb.rules:
        if any(c.var_code == target for c in rule.conclusions):
            assert rule.premises[0].var_code == kind, rule.name


def test_unrated_titles_only_for_adults():

    adults = titles.AUDIENCE_OPTIONS['adultos (18 anos ou mais)']
    assert 'não informada' in adults
    for option, ratings in titles.AUDIENCE_OPTIONS.items():
        if option != 'adultos (18 anos ou mais)':
            assert 'não informada' not in ratings
