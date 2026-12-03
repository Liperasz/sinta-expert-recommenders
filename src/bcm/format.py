"""Reader and writer for the Expert SINTA 1.1 knowledge base file (.BCM).

The layout mirrors TExpertSystem.SaveToFile / LoadFromFile from the original Delphi
source (LIBRARY/EXSYSTEM.PAS): packed records, 16-bit little-endian integers,
ShortString fields of 256 bytes and the 6-byte Turbo Pascal `real` (Real48).
"""

import math
import struct

from bcm.model import (
    Conclusion,
    Formula,
    KnowledgeBase,
    Premise,
    Question,
    Rule,
    Target,
    Value,
    Variable,
)


HEADER = bytes([45, 12, 189, 22, 99, 40, 243, 151, 202, 34])
ENCODING = 'cp1252'
STRING_SIZE = 256
OPERATOR_SIZE = 3
TOTAL_PERMISSION = 1


class BcmError(Exception):
    pass


# converts a python float into the 6-byte Real48 used by Delphi 2/3
def encode_real48(value):

    if value == 0:
        return bytes(6)

    sign = 0x80 if value < 0 else 0
    fraction, exponent = math.frexp(abs(value))

    # frexp gives 0.5 <= fraction < 1, Real48 wants 1.mantissa (hidden bit)
    mantissa = round((fraction * 2 - 1) * (1 << 39))
    biased = exponent + 128
    if mantissa == 1 << 39:
        mantissa = 0
        biased += 1

    if not 1 <= biased <= 255:
        raise BcmError(f'value out of Real48 range: {value}')

    raw = mantissa.to_bytes(5, 'little')
    return bytes([biased]) + raw[:4] + bytes([raw[4] | sign])


def decode_real48(raw):

    if raw[0] == 0:
        return 0.0

    sign = -1 if raw[5] & 0x80 else 1
    mantissa = int.from_bytes(raw[1:5] + bytes([raw[5] & 0x7F]), 'little')

    return sign * (1 + mantissa / (1 << 39)) * 2.0 ** (raw[0] - 129)


# order in which SaveToFile writes the records of a sorted list, so that the
# binary trees SINTA rebuilds on load stay balanced (two zig-zag passes from the middle)
def balanced_order(items):

    count = len(items)
    if count == 0:
        return []

    order = []
    passes = 2 if count > 1 else 1
    for j in range(passes):

        start = count // 2 if j == 0 else count // 2 - 1
        left = start
        right = start + 2

        while (0 <= left < count) or (0 <= right < count):
            if 0 <= left < count:
                order.append(items[left])
                left -= 2
            if 0 <= right < count:
                order.append(items[right])
                right += 2

    return order


class _Writer:

    def __init__(self):
        self.chunks = []

    def raw(self, data):
        self.chunks.append(data)

    def int16(self, value):
        self.chunks.append(struct.pack('<h', value))

    def bool(self, value):
        self.chunks.append(b'\x01' if value else b'\x00')

    def string(self, text, size=STRING_SIZE):

        data = text.encode(ENCODING)
        if len(data) > size - 1:
            raise BcmError(f'string longer than {size - 1} bytes: {text!r}')

        # pascal ShortString: length byte + text, padded to the declared size
        self.chunks.append(bytes([len(data)]) + data + bytes(size - 1 - len(data)))

    def real(self, value):
        self.chunks.append(encode_real48(value))

    def getvalue(self):
        return b''.join(self.chunks)


class _Reader:

    def __init__(self, data):
        self.data = data
        self.offset = 0

    def take(self, size):

        if self.offset + size > len(self.data):
            raise BcmError('unexpected end of file')

        chunk = self.data[self.offset:self.offset + size]
        self.offset += size
        return chunk

    def int16(self):
        return struct.unpack('<h', self.take(2))[0]

    def bool(self):
        return self.take(1)[0] != 0

    def string(self, size=STRING_SIZE):
        chunk = self.take(size)
        return chunk[1:1 + chunk[0]].decode(ENCODING)

    def real(self):
        return decode_real48(self.take(6))


def validate(kb):

    var_codes = {v.code for v in kb.variables}
    val_codes = {v.code: v.var_code for v in kb.values}

    if len(var_codes) != len(kb.variables):
        raise BcmError('duplicated variable code')
    if len(val_codes) != len(kb.values):
        raise BcmError('duplicated value code')
    if len({r.code for r in kb.rules}) != len(kb.rules):
        raise BcmError('duplicated rule code')

    for value in kb.values:
        if value.var_code not in var_codes:
            raise BcmError(f'value {value.name!r} points to a missing variable')

    for rule in kb.rules:

        if not rule.premises or not rule.conclusions:
            raise BcmError(f'rule {rule.code} needs premises and conclusions')
        if rule.premises[-1].conect != 2 or any(p.conect == 2 for p in rule.premises[:-1]):
            raise BcmError(f'rule {rule.code}: only the last premise may carry THEN')

        # yes/no codes (-2/-3) are valid for variables without listed values
        for item in rule.premises + rule.conclusions:
            if item.var_code not in var_codes:
                raise BcmError(f'rule {rule.code} uses a missing variable')
            if item.val_code >= 0 and val_codes.get(item.val_code) != item.var_code:
                raise BcmError(f'rule {rule.code} uses value {item.val_code} of another variable')

    for item in kb.questions + kb.targets:
        if item.var_code not in var_codes:
            raise BcmError(f'question/target uses missing variable {item.var_code}')


def dumps(kb):

    validate(kb)
    w = _Writer()

    # header (version 1.1) and protection record without password
    w.raw(HEADER)
    w.string('')
    w.int16(TOTAL_PERMISSION)
    w.bool(False)

    # general info, opening text and default certainty formulas
    w.string(kb.name)
    w.string(kb.authors)
    w.int16(len(kb.overture))
    for line in kb.overture:
        w.string(line)
    w.string(kb.help_file)
    w.bool(kb.show_intro)
    for _ in range(3):
        w.string('')
        w.bool(True)

    variables = balanced_order(sorted(kb.variables, key=lambda v: v.code))
    w.int16(len(variables))
    for var in variables:
        w.int16(var.code)
        w.string(var.name)
        w.bool(var.multi)
        w.bool(var.numeric)

    values = balanced_order(sorted(kb.values, key=lambda v: v.code))
    w.int16(len(values))
    for value in values:
        w.int16(value.code)
        w.string(value.name)
        w.int16(value.var_code)
        w.int16(value.position)

    # heads and tails follow the balanced order of the rules they belong to
    rules = balanced_order(sorted(kb.rules, key=lambda r: r.code))

    w.int16(sum(len(r.conclusions) for r in rules))
    for rule in rules:
        for head in rule.conclusions:
            w.int16(rule.code)
            w.int16(head.var_code)
            w.int16(head.val_code)
            w.real(head.cnf)

    w.int16(sum(len(r.premises) for r in rules))
    for rule in rules:
        for tail in rule.premises:
            w.int16(rule.code)
            w.int16(tail.var_code)
            w.string(tail.operator, OPERATOR_SIZE)
            w.int16(tail.val_code)
            w.int16(tail.conect)
            w.bool(tail.neg)

    w.int16(len(rules))
    for rule in rules:
        w.int16(rule.code)
        w.string(rule.name)
        w.int16(rule.position)

    formulas = balanced_order(sorted(kb.formulas, key=lambda f: f.code))
    w.int16(len(formulas))
    for formula in formulas:
        w.int16(formula.code)
        w.string(formula.text)

    questions = balanced_order(sorted(kb.questions, key=lambda q: q.var_code))
    w.int16(len(questions))
    for question in questions:
        w.int16(question.var_code)
        w.string(question.text)
        w.int16(len(question.why))
        for line in question.why:
            w.string(line)
        w.bool(question.use_cnf)

    # targets keep the user order (it is a plain list, not a tree)
    w.int16(len(kb.targets))
    for target in kb.targets:
        w.int16(target.var_code)
        w.bool(target.show_results)

    contexts = balanced_order(sorted(kb.contexts))
    w.int16(len(contexts))
    for code, context in contexts:
        w.int16(code)
        w.int16(context)

    w.int16(kb.priority)
    w.real(kb.min_value)
    w.bool(kb.examine_all)

    return w.getvalue()


def loads(data):

    if data[:9] != HEADER[:9]:
        raise BcmError('not an Expert SINTA file')
    if data[9] != HEADER[9]:
        raise BcmError('only version 1.1 files are supported')

    r = _Reader(data)
    r.take(len(HEADER))
    r.string()
    r.int16()
    r.bool()

    kb = KnowledgeBase()
    kb.name = r.string()
    kb.authors = r.string()
    kb.overture = [r.string() for _ in range(r.int16())]
    kb.help_file = r.string()
    kb.show_intro = r.bool()
    for _ in range(3):
        r.string()
        r.bool()

    for _ in range(r.int16()):
        kb.variables.append(Variable(r.int16(), r.string(), r.bool(), r.bool()))

    for _ in range(r.int16()):
        kb.values.append(Value(r.int16(), r.string(), r.int16(), r.int16()))

    # heads and tails are linked to the rules by code after reading everything
    heads = []
    for _ in range(r.int16()):
        heads.append((r.int16(), Conclusion(r.int16(), r.int16(), r.real())))

    tails = []
    for _ in range(r.int16()):
        code = r.int16()
        var_code = r.int16()
        operator = r.string(OPERATOR_SIZE)
        tails.append((code, Premise(var_code, operator, r.int16(), r.int16(), r.bool())))

    rules = {}
    for _ in range(r.int16()):
        rule = Rule(r.int16(), r.string(), r.int16())
        rules[rule.code] = rule
        kb.rules.append(rule)
    for code, head in heads:
        rules[code].conclusions.append(head)
    for code, tail in tails:
        rules[code].premises.append(tail)

    for _ in range(r.int16()):
        kb.formulas.append(Formula(r.int16(), r.string()))

    for _ in range(r.int16()):
        var_code = r.int16()
        text = r.string()
        why = [r.string() for _ in range(r.int16())]
        kb.questions.append(Question(var_code, text, why, r.bool()))

    for _ in range(r.int16()):
        kb.targets.append(Target(r.int16(), r.bool()))

    for _ in range(r.int16()):
        kb.contexts.append((r.int16(), r.int16()))

    kb.priority = r.int16()
    kb.min_value = r.real()
    kb.examine_all = r.bool()

    if r.offset != len(data):
        raise BcmError(f'{len(data) - r.offset} trailing bytes')

    return kb


def save(kb, path):
    with open(path, 'wb') as file:
        file.write(dumps(kb))


def load(path):
    with open(path, 'rb') as file:
        return loads(file.read())
