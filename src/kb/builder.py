import unicodedata

from bcm.model import (
    AND,
    THEN,
    Conclusion,
    KnowledgeBase,
    Premise,
    Question,
    Rule,
    Target,
    Value,
    Variable,
)


# SINTA truncates long names in its windows and stores at most 255 bytes
MAX_NAME = 255


# SINTA only knows cp1252, so letters outside it (ō, ł, ğ...) lose the accent
def to_cp1252(text):

    out = []
    for char in text:
        try:
            char.encode('cp1252')
            out.append(char)
        except UnicodeEncodeError:
            base = unicodedata.normalize('NFKD', char).encode('cp1252', 'ignore').decode('cp1252')
            out.append(base or '?')

    return ''.join(out)


class KbBuilder:
    """Builds a KnowledgeBase by variable/value names, assigning the numeric codes."""

    def __init__(self, name, authors, overture):

        self.kb = KnowledgeBase(name=to_cp1252(name), authors=to_cp1252(authors), overture=[to_cp1252(line) for line in overture])
        self.var_codes = {}
        self.value_codes = {}
        self.rule_keys = set()

    def variable(self, name, values=(), multi=False, question=None, why=()):

        if name in self.var_codes:
            raise ValueError(f'variable already exists: {name}')

        code = len(self.var_codes) + 1
        self.var_codes[name] = code
        self.kb.variables.append(Variable(code, to_cp1252(name), multi=multi))

        for value in values:
            self.value(name, value)

        if question:
            self.kb.questions.append(Question(code, to_cp1252(question), [to_cp1252(w) for w in why]))

        return code

    # adds a value to a variable (ignored when it already exists)
    def value(self, var_name, value_name):

        key = (var_name, value_name)
        if key in self.value_codes:
            return self.value_codes[key]

        stored = to_cp1252(value_name)
        if len(stored.encode('cp1252')) > MAX_NAME:
            raise ValueError(f'value name too long: {value_name}')

        var_code = self.var_codes[var_name]
        position = sum(1 for v in self.kb.values if v.var_code == var_code) + 1
        code = len(self.value_codes) + 1
        self.value_codes[key] = code
        self.kb.values.append(Value(code, stored, var_code, position))

        return code

    def has_value(self, var_name, value_name):
        return (var_name, value_name) in self.value_codes

    def rule(self, name, premises, conclusions):
        """premises: [(var, value)] joined by E; conclusions: [(var, value, cnf)].
        Duplicated rules (same premises and conclusions) are skipped."""

        key = (tuple(sorted(premises)), tuple(sorted(conclusions)))
        if key in self.rule_keys:
            return False
        self.rule_keys.add(key)

        code = len(self.kb.rules) + 1
        rule = Rule(code, to_cp1252(name), code)

        for i, (var_name, value_name) in enumerate(premises):
            conect = THEN if i == len(premises) - 1 else AND
            rule.premises.append(Premise(self.var_codes[var_name], '=', self.value_codes[(var_name, value_name)], conect))

        for var_name, value_name, cnf in conclusions:
            rule.conclusions.append(Conclusion(self.var_codes[var_name], self.value(var_name, value_name), cnf))

        self.kb.rules.append(rule)
        return True

    def target(self, var_name, show_results=True):
        self.kb.targets.append(Target(self.var_codes[var_name], show_results))

    def build(self):
        return self.kb
