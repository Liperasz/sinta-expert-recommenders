"""Controlled vocabularies (shown to the user in Portuguese) and validation of the
researched data files. Every enum value here becomes a value inside SINTA."""


CELEBRITY_ENUMS = {
    'kind': [
        'ator/atriz',
        'cantor(a)/músico(a)',
        'atleta',
        'apresentador(a)/comunicador(a)',
        'humorista',
        'influenciador(a) digital',
        'modelo',
        'personagem fictício',
    ],
    'gender': ['masculino', 'feminino', 'não se aplica'],
    'origin': [
        'Brasil',
        'Estados Unidos',
        'Canadá',
        'Reino Unido/Irlanda',
        'Europa (outros)',
        'América Latina (outros)',
        'Ásia',
        'África',
        'Oceania',
        'não se aplica',
    ],
    'era': [
        'antes de 1970',
        '1970-1989',
        '1990-1999',
        '2000-2009',
        '2010-2019',
        '2020 em diante',
    ],
    'hair_color': [
        'preto',
        'castanho',
        'loiro',
        'ruivo',
        'grisalho/branco',
        'colorido (não natural)',
        'careca/raspado',
        'não informado',
    ],
    'hair_length': ['curto', 'médio', 'longo', 'careca/raspado', 'não informado'],
    'eye_color': ['castanhos/pretos', 'azuis', 'verdes', 'mel/avelã', 'cinza', 'não humanos/outros', 'não informado'],
    'build': ['magro', 'atlético/musculoso', 'médio', 'robusto/corpulento', 'não informado'],
    'facial_hair': ['barba', 'bigode', 'cavanhaque', 'sem pelos faciais', 'não informado'],
    'marks': ['tatuagens visíveis', 'óculos', 'sardas', 'piercings', 'cicatriz marcante', 'nenhuma'],
    'domains': [
        # music
        'pop', 'rock', 'sertanejo', 'funk', 'MPB', 'samba/pagode', 'rap/hip-hop', 'eletrônica', 'forró/piseiro',
        'gospel', 'K-pop', 'R&B/soul', 'latina/reggaeton', 'country', 'jazz/blues', 'axé', 'bossa nova',
        # screen
        'ação', 'comédia', 'drama', 'terror', 'ficção científica', 'fantasia', 'romance', 'super-herói',
        'animação', 'novela', 'suspense', 'infantil',
        # sports
        'futebol', 'basquete', 'tênis', 'automobilismo', 'vôlei', 'atletismo', 'natação', 'lutas/MMA',
        'ginástica', 'skate/surfe',
        # others
        'humor', 'jornalismo', 'reality show', 'moda', 'games',
    ],
    'media': [
        'cinema',
        'televisão/novelas',
        'séries de streaming',
        'música',
        'esporte',
        'internet/redes sociais',
        'quadrinhos',
        'games',
        'anime/mangá',
        'literatura',
        'teatro',
    ],
    'universes': [
        'Marvel', 'DC', 'Star Wars', 'Harry Potter', 'Disney', 'Pixar', 'Senhor dos Anéis/Hobbit',
        'Velozes e Furiosos', 'Missão Impossível', 'James Bond', 'Jogos Vorazes', 'Crepúsculo',
        'Piratas do Caribe', 'Matrix', 'Shrek/DreamWorks', 'Game of Thrones', 'Stranger Things',
        'Simpsons', 'Pokémon', 'Nintendo', 'anime japonês', 'novelas da Globo', 'Turma da Mônica',
        'Sítio do Picapau Amarelo', 'Copa do Mundo', 'Olimpíadas', 'reality shows', 'nenhum desses',
    ],
    'awards': [
        'Oscar', 'Emmy', 'Grammy', 'Grammy Latino', 'Globo de Ouro', 'Bola de Ouro/Melhor do Mundo FIFA',
        'medalha olímpica', 'título mundial', 'Palma de Ouro/Cannes', 'nenhum dos citados',
    ],
}

CELEBRITY_MULTI = {'marks', 'domains', 'media', 'universes', 'awards'}

# buckets computed from height_cm (shared by real people and characters)
HEIGHT_BUCKETS = [
    (0, 165, 'baixa (até 1,65 m)'),
    (166, 179, 'média (1,66 m a 1,79 m)'),
    (180, 400, 'alta (1,80 m ou mais)'),
]
HEIGHT_UNKNOWN = 'não informada'


TITLE_ENUMS = {
    'kind': ['filme', 'série', 'minissérie', 'novela'],
    'genres': [
        'ação', 'aventura', 'comédia', 'drama', 'terror', 'suspense', 'ficção científica', 'fantasia',
        'romance', 'animação', 'documentário', 'musical', 'crime/policial', 'guerra', 'faroeste',
        'biografia', 'histórico', 'família/infantil', 'super-herói', 'mistério', 'esporte',
    ],
    'tones': [
        'leve/divertido',
        'emocionante/inspirador',
        'sombrio/pesado',
        'tenso/eletrizante',
        'romântico',
        'reflexivo/cabeça',
        'nostálgico',
        'assustador',
    ],
    'origin': [
        'Brasil',
        'Estados Unidos',
        'Reino Unido/Irlanda',
        'Europa (outros)',
        'Japão',
        'Coreia do Sul',
        'Ásia (outros)',
        'América Latina (outros)',
        'outros',
    ],
    'language': ['português', 'inglês', 'espanhol', 'francês', 'japonês', 'coreano', 'italiano', 'alemão', 'outro'],
    # 'não informada' = no ClassInd rating found in the sources; only offered to adults
    'age_rating': ['Livre', '10 anos', '12 anos', '14 anos', '16 anos', '18 anos', 'não informada'],
    'awards': [
        'Oscar de Melhor Filme',
        'Oscar (outras categorias)',
        'indicado ao Oscar',
        'Palma de Ouro',
        'Globo de Ouro',
        'Emmy',
        'Emmy Internacional',
        'nenhum dos citados',
    ],
    'based_on': [
        'história original',
        'livro/literatura',
        'fatos reais',
        'quadrinhos/HQ',
        'jogo/game',
        'remake/outra obra audiovisual',
        'peça/musical',
    ],
    'audience': ['infantil/família', 'adolescente/jovem', 'adulto'],
}

TITLE_MULTI = {'genres', 'tones', 'awards', 'based_on'}

RUNTIME_BUCKETS = [
    (0, 90, 'curta (até 1h30)'),
    (91, 120, 'média (1h31 a 2h)'),
    (121, 150, 'longa (2h01 a 2h30)'),
    (151, 1000, 'muito longa (mais de 2h30)'),
]
SEASON_BUCKETS = [
    (1, 1, 'temporada única'),
    (2, 4, '2 a 4 temporadas'),
    (5, 100, '5 ou mais temporadas'),
]
NOVELA_LENGTH = 'novela (dezenas de capítulos)'

RATING_BUCKETS = [
    (8.0, 10.0, 'aclamado (nota 8 ou mais)'),
    (7.0, 7.99, 'muito bem avaliado (7 a 7,9)'),
    (0.0, 6.99, 'avaliação mediana (abaixo de 7)'),
]

DECADE_BUCKETS = [
    (0, 1969, 'antes de 1970'),
    (1970, 1979, 'anos 1970'),
    (1980, 1989, 'anos 1980'),
    (1990, 1999, 'anos 1990'),
    (2000, 2009, 'anos 2000'),
    (2010, 2019, 'anos 2010'),
    (2020, 2100, 'anos 2020'),
]


def bucket(value, buckets, unknown=None):

    if value is None:
        return unknown

    for low, high, label in buckets:
        if low <= value <= high:
            return label

    return unknown


# checks one researched item against the enums and returns a list of problems
def check_item(item, enums, multi_fields, required):

    problems = []
    for key in required:
        if item.get(key) in (None, '', []):
            problems.append(f'missing {key}')

    for key, allowed in enums.items():

        if key not in item:
            problems.append(f'missing {key}')
            continue

        if key in multi_fields:
            values = item[key]
            if not isinstance(values, list) or not values:
                problems.append(f'{key} must be a non-empty list')
                continue
        else:
            values = [item[key]]

        for value in values:
            if value not in allowed:
                problems.append(f'{key}: invalid value {value!r}')

    if not item.get('sources'):
        problems.append('no sources')

    return problems


def check_celebrity(item):
    return check_item(item, CELEBRITY_ENUMS, CELEBRITY_MULTI, ['name', 'known_for'])


def check_title(item):

    problems = check_item(item, TITLE_ENUMS, TITLE_MULTI, ['title', 'year', 'main_cast'])

    # films need the runtime, series the number of seasons
    if item.get('kind') == 'filme' and not item.get('runtime_min'):
        problems.append('film without runtime_min')
    if item.get('kind') in ('série', 'minissérie') and not item.get('seasons'):
        problems.append('series without seasons')

    return problems
