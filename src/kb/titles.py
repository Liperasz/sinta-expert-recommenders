from collections import Counter

from kb.builder import KbBuilder
from kb.schema import (
    DECADE_BUCKETS,
    NOVELA_LENGTH,
    RUNTIME_BUCKETS,
    SEASON_BUCKETS,
    TITLE_ENUMS,
    bucket,
)


TARGET = 'título recomendado'
NONE_VALUES = {'nenhum dos citados', None, ''}

# a person becomes an answer option only if they appear in this many titles
MIN_TITLES_PER_PERSON = 2

ACTOR_VARS = {
    'Brasil': 'ator ou atriz nacional',
    'outros': 'ator ou atriz internacional',
}

TIME_OPTIONS = {
    'uma sessão rápida (até 1h30)': ['curta (até 1h30)'],
    'uma sessão de até 2h': ['curta (até 1h30)', 'média (1h31 a 2h)'],
    'uma sessão de até 2h30': ['curta (até 1h30)', 'média (1h31 a 2h)', 'longa (2h01 a 2h30)'],
    'uma sessão longa (mais de 2h30)': [label for _, _, label in RUNTIME_BUCKETS],
    'alguns dias (temporada única)': ['temporada única'],
    'algumas semanas (até 4 temporadas)': ['temporada única', '2 a 4 temporadas'],
    'meses (séries longas e novelas)': [label for _, _, label in SEASON_BUCKETS] + [NOVELA_LENGTH],
}

AUDIENCE_OPTIONS = {
    'crianças (até 10 anos)': ['Livre', '10 anos'],
    'pré-adolescentes (até 12 anos)': ['Livre', '10 anos', '12 anos'],
    'adolescentes (até 14 anos)': ['Livre', '10 anos', '12 anos', '14 anos'],
    'jovens (até 16 anos)': ['Livre', '10 anos', '12 anos', '14 anos', '16 anos'],
    'adultos (18 anos ou mais)': TITLE_ENUMS['age_rating'],
}

ERA = {
    'antes de 1970': 'clássico',
    'anos 1970': 'clássico',
    'anos 1980': 'retrô',
    'anos 1990': 'retrô',
    'anos 2000': 'contemporâneo',
    'anos 2010': 'recente',
    'anos 2020': 'recente',
}

# experiência desejada = algum gênero do grupo combinado com algum clima do grupo
EXPERIENCES = {
    'adrenalina': (
        {'ação', 'aventura', 'guerra', 'faroeste', 'super-herói', 'esporte'},
        {'tenso/eletrizante', 'emocionante/inspirador'},
    ),
    'boas risadas': (
        {'comédia', 'família/infantil', 'animação', 'musical'},
        {'leve/divertido'},
    ),
    'emoção e lágrimas': (
        {'drama', 'romance', 'biografia', 'musical', 'esporte', 'família/infantil', 'animação'},
        {'emocionante/inspirador', 'nostálgico'},
    ),
    'medo e suspense': (
        {'terror', 'suspense', 'mistério', 'crime/policial'},
        {'assustador', 'tenso/eletrizante', 'sombrio/pesado'},
    ),
    'mente desafiada': (
        {'ficção científica', 'mistério', 'drama', 'suspense', 'documentário', 'fantasia'},
        {'reflexivo/cabeça'},
    ),
    'magia e imaginação': (
        {'fantasia', 'animação', 'ficção científica', 'família/infantil', 'super-herói', 'aventura'},
        {'leve/divertido', 'emocionante/inspirador', 'nostálgico'},
    ),
    'realidade nua e crua': (
        {'crime/policial', 'drama', 'histórico', 'guerra', 'biografia', 'documentário'},
        {'sombrio/pesado', 'reflexivo/cabeça'},
    ),
    'romance no ar': (
        {'romance', 'comédia', 'drama', 'musical'},
        {'romântico'},
    ),
}

# pesos baixos pra combinação c1 + c2 - c1*c2 do SINTA não saturar todo mundo perto de 100%
CNF = {
    'franchise': 0.40,
    'actor': 0.35,
    'director': 0.30,
    'experience': 0.30,
    'duration': 0.20,
    'award': 0.18,
    'genre': 0.15,
    'based_on': 0.15,
    'origin': 0.12,
    'tone': 0.12,
}

OVERTURE = [
    'Recomenda filmes, séries, minisséries e novelas,',
    'nacionais e internacionais, a partir da',
    'experiência que você procura (gênero + clima),',
    'tempo disponível, época, origem, faixa etária,',
    'atores, diretores, franquias e prêmios.',
    '',
    'Marque uma ou mais opções em cada pergunta:',
    'quanto mais coisas combinarem, maior o grau de',
    'confiança. Fontes: Wikipedia, Wikidata, ClassInd.',
]


def item_label(item):

    kind = '' if item['kind'] == 'filme' else f"{item['kind']}, "
    return f"{item['title']} ({kind}{item['year']})"


def duration(item):

    if item['kind'] == 'novela':
        return NOVELA_LENGTH
    if item['kind'] == 'filme':
        return bucket(item.get('runtime_min'), RUNTIME_BUCKETS)

    # minissérie conta como temporada única
    return bucket(item.get('seasons') or 1, SEASON_BUCKETS)


def experiences(item):

    genres = set(item['genres'])
    tones = set(item['tones'])

    return sorted(name for name, (g, t) in EXPERIENCES.items() if genres & g and tones & t)


def frequent_people(items, key):

    counts = Counter()
    for item in items:
        people = item.get(key) or []
        if isinstance(people, str):
            people = [people]
        counts.update(set(people))

    return sorted(p for p, n in counts.items() if n >= MIN_TITLES_PER_PERSON)


# separa os atores frequentes pela origem da maioria dos títulos deles
def split_actors(items, actors):

    origins = {actor: Counter() for actor in actors}
    for item in items:
        for actor in set(item.get('main_cast') or []):
            if actor in origins:
                origins[actor][item['origin'] == 'Brasil'] += 1

    groups = {ACTOR_VARS['Brasil']: [], ACTOR_VARS['outros']: []}
    for actor in actors:
        brazilian = origins[actor][True] >= origins[actor][False]
        groups[ACTOR_VARS['Brasil' if brazilian else 'outros']].append(actor)

    return groups


def add_questions(b, items, actors, directors, franchises):

    b.variable('formato', TITLE_ENUMS['kind'], multi=True,
               question='Que formato você quer assistir?',
               why=['O formato define se o tempo disponível conta em minutos ou em temporadas.'])
    b.variable('gênero', TITLE_ENUMS['genres'], multi=True,
               question='Quais gêneros te interessam?',
               why=['Gênero e clima juntos definem a experiência que você procura.'])
    b.variable('clima', TITLE_ENUMS['tones'], multi=True,
               question='Qual clima você quer sentir?',
               why=['Gênero e clima juntos definem a experiência que você procura.'])
    b.variable('tempo disponível', list(TIME_OPTIONS), multi=True,
               question='Quanto tempo você tem disponível?',
               why=['O tempo disponível é convertido na duração ideal do filme ou da série.'])
    b.variable('década', [label for _, _, label in DECADE_BUCKETS], multi=True,
               question='De quais décadas você prefere?',
               why=['A década é agrupada em épocas (clássico, retrô, contemporâneo, recente).'])
    b.variable('origem', TITLE_ENUMS['origin'], multi=True,
               question='Produções de onde?',
               why=['Usada junto com o idioma original da obra.'])
    b.variable('idioma original', TITLE_ENUMS['language'], multi=True,
               question='Em qual idioma original?',
               why=['Usado junto com a origem da obra.'])
    b.variable('quem vai assistir', list(AUDIENCE_OPTIONS), multi=True,
               question='Quem vai assistir? (marque a pessoa mais nova)',
               why=['A faixa etária filtra as obras pela classificação indicativa (ClassInd).'])
    b.variable('reconhecimento', [a for a in TITLE_ENUMS['awards'] if a not in NONE_VALUES], multi=True,
               question='Faz questão de algum prêmio?',
               why=['Prêmios indicam obras reconhecidas pela crítica.'])
    b.variable('inspiração', TITLE_ENUMS['based_on'], multi=True,
               question='A história deve ser baseada em quê?',
               why=['A origem da história (livro, fatos reais, HQ...) muda muito a experiência.'])

    # atores divididos em duas perguntas pra lista não ficar enorme
    for var, names in actors.items():
        if names:
            where = 'nacional' if var == ACTOR_VARS['Brasil'] else 'internacional'
            b.variable(var, names, multi=True,
                       question=f'Algum ator ou atriz {where} que você gosta?',
                       why=['Só aparecem nomes com pelo menos dois títulos na base.'])
    if directors:
        b.variable('diretor(a) ou criador(a) favorito(a)', directors, multi=True,
                   question='Algum diretor(a) ou criador(a) preferido(a)?',
                   why=['Só aparecem nomes com pelo menos dois títulos na base.'])
    if franchises:
        b.variable('franquia', franchises, multi=True,
                   question='Curte alguma dessas franquias?',
                   why=['Fazer parte de uma franquia é uma evidência forte de recomendação.'])


def add_intermediates(b):

    b.variable('experiência desejada', multi=True)
    for name, (genres, tones) in EXPERIENCES.items():
        for genre in sorted(genres):
            for tone in sorted(tones):
                b.rule(f'experiência: {name}', [('gênero', genre), ('clima', tone)], [('experiência desejada', name, 1.0)])

    b.variable('duração ideal', multi=True)
    for option, lengths in TIME_OPTIONS.items():
        b.rule(f'duração ideal: {option}', [('tempo disponível', option)], [('duração ideal', length, 1.0) for length in lengths])

    b.variable('classificação adequada', multi=True)
    for option, ratings in AUDIENCE_OPTIONS.items():
        b.rule(f'classificação: {option}', [('quem vai assistir', option)], [('classificação adequada', r, 1.0) for r in ratings])

    b.variable('época', multi=True)
    for decade, era in ERA.items():
        b.rule(f'época: {era}', [('década', decade)], [('época', era, 1.0)])


def item_rules(b, item, actors, directors, franchises):

    label = item_label(item)
    name = label
    target = lambda cnf: [(TARGET, label, cnf)]

    # toda regra do título exige que a classificação indicativa seja adequada ao público
    rating = ('classificação adequada', item['age_rating'])

    for experience in experiences(item):
        b.rule(f'{name}: {experience}', [('experiência desejada', experience), rating], target(CNF['experience']))

    length = duration(item)
    if length:
        b.rule(f'{name}: duração', [('duração ideal', length), ('formato', item['kind']), rating], target(CNF['duration']))

    era = ERA[bucket(item['year'], DECADE_BUCKETS)]
    for genre in item['genres']:
        b.rule(f'{name}: {genre}', [('gênero', genre), ('época', era), rating], target(CNF['genre']))
    for tone in item['tones']:
        b.rule(f'{name}: {tone}', [('clima', tone), ('formato', item['kind']), rating], target(CNF['tone']))

    b.rule(f'{name}: origem', [('origem', item['origin']), ('idioma original', item['language']), rating], target(CNF['origin']))

    for actor in item.get('main_cast') or []:
        if actor in actors:
            b.rule(f'{name}: {actor}', [(actors[actor], actor), rating], target(CNF['actor']))

    if item.get('director') in directors:
        b.rule(f"{name}: {item['director']}", [('diretor(a) ou criador(a) favorito(a)', item['director']), rating], target(CNF['director']))

    if item.get('franchise') in franchises:
        b.rule(f"{name}: {item['franchise']}", [('franquia', item['franchise']), rating], target(CNF['franchise']))

    for award in item['awards']:
        if award not in NONE_VALUES:
            b.rule(f'{name}: {award}', [('reconhecimento', award), rating], target(CNF['award']))

    for source in item['based_on']:
        b.rule(f'{name}: {source}', [('inspiração', source), rating], target(CNF['based_on']))


def build(items, authors):

    actors = split_actors(items, frequent_people(items, 'main_cast'))
    directors = frequent_people(items, 'director')

    # franquia com um título só não ajuda a escolher nada
    franchise_counts = Counter(i['franchise'] for i in items if i.get('franchise'))
    franchises = sorted(f for f, n in franchise_counts.items() if n >= MIN_TITLES_PER_PERSON)

    b = KbBuilder('Recomendador de Filmes, Séries e Novelas', authors, OVERTURE)
    add_questions(b, items, actors, directors, franchises)
    add_intermediates(b)
    b.variable(TARGET, multi=True)

    actor_var = {actor: var for var, names in actors.items() for actor in names}
    for item in sorted(items, key=lambda x: (x['title'], x['year'])):
        item_rules(b, item, actor_var, set(directors), set(franchises))

    b.target(TARGET)
    return b.build()
