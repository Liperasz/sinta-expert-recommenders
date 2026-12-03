from dataclasses import dataclass, field


# special value codes used by Expert SINTA for yes/no variables
YES = -2
NO = -3

# connectives stored on each premise (the connective that comes AFTER it)
AND = 0
OR = 1
THEN = 2


@dataclass
class Variable:

    code: int
    name: str
    multi: bool = False
    numeric: bool = False


@dataclass
class Value:

    code: int
    name: str
    var_code: int
    position: int


@dataclass
class Premise:

    var_code: int
    operator: str
    val_code: int
    conect: int = AND
    neg: bool = False


@dataclass
class Conclusion:

    var_code: int
    val_code: int
    cnf: float = 1.0


@dataclass
class Rule:

    code: int
    name: str
    position: int
    premises: list = field(default_factory=list)
    conclusions: list = field(default_factory=list)


@dataclass
class Question:

    var_code: int
    text: str
    why: list = field(default_factory=list)
    use_cnf: bool = False


@dataclass
class Target:

    var_code: int
    show_results: bool = True


@dataclass
class Formula:

    code: int
    text: str


@dataclass
class KnowledgeBase:

    name: str = 'SEM NOME'
    authors: str = ''
    overture: list = field(default_factory=list)
    help_file: str = ''
    show_intro: bool = True
    variables: list = field(default_factory=list)
    values: list = field(default_factory=list)
    rules: list = field(default_factory=list)
    formulas: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    targets: list = field(default_factory=list)
    contexts: list = field(default_factory=list)
    priority: int = AND
    min_value: float = 0.5
    examine_all: bool = False
