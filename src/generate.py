"""Generates the Expert SINTA knowledge bases (bases/*.bcm) from the curated data files."""

import argparse
import json
from pathlib import Path

from bcm.format import load, save
from kb import celebrities, titles
from kb.schema import check_celebrity, check_title


ROOT = Path(__file__).resolve().parent.parent
AUTHORS = 'Felipe Fonseca - Fundamentos de Sistemas Inteligentes (UTFPR)'

BASES = {
    'celebrities': (celebrities, check_celebrity, 'celebrities.json', 'celebridades.bcm'),
    'titles': (titles, check_title, 'titles.json', 'filmes.bcm'),
}


def load_items(path, check):

    items = json.loads(path.read_text(encoding='utf-8'))

    # a broken item would generate wrong rules, so the whole build stops
    problems = {i: check(item) for i, item in enumerate(items)}
    problems = {i: p for i, p in problems.items() if p}
    if problems:
        details = '\n'.join(f'  item {i}: {p}' for i, p in list(problems.items())[:20])
        raise SystemExit(f'{path.name} has {len(problems)} invalid items:\n{details}')

    return items


def main():

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bases', nargs='*', choices=list(BASES), default=list(BASES))
    parser.add_argument('--out', type=Path, default=ROOT / 'bases')
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.bases or BASES:

        module, check, data_file, bcm_file = BASES[name]
        items = load_items(ROOT / 'data' / data_file, check)
        kb = module.build(items, AUTHORS)

        path = args.out / bcm_file
        save(kb, path)

        # reading the file back guarantees the binary is consistent
        load(path)

        premises = sum(len(r.premises) for r in kb.rules)
        print(
            f'{bcm_file}: {len(items)} items, {len(kb.variables)} variables, '
            f'{len(kb.values)} values, {len(kb.questions)} questions, '
            f'{len(kb.rules)} rules ({premises} premises)'
        )


if __name__ == '__main__':
    main()
