from kb.builder import KbBuilder
from kb.schema import CELEBRITY_ENUMS, HEIGHT_BUCKETS, HEIGHT_UNKNOWN, bucket


UNKNOWN = 'não informado'
NONE_VALUES = {'nenhuma', 'nenhum desses', 'nenhum dos citados', 'não se aplica', UNKNOWN, HEIGHT_UNKNOWN}

TARGET = 'celebridade recomendada'

# questions: variable -> (enum key, question text, why)
QUESTIONS = {
    'tipo de celebridade': (
        'kind',
        'Que tipo de celebridade você procura?',
        'O tipo define o universo de pessoas e personagens que serão avaliados.',
    ),
    'gênero': (
        'gender',
        'De qual gênero?',
        'Usado junto com o tipo para montar a identidade da celebridade.',
    ),
    'origem': (
        'origin',
        'De qual país ou região?',
        'Combinada com a geração, a origem aproxima o perfil de carreira.',
    ),
    'época de destaque': (
        'era',
        'Em que época ficou famosa?',
        'A época é convertida em uma geração (clássica, anos 90/2000 ou atual).',
    ),
    'cor do cabelo': (
        'hair_color',
        'Qual a cor do cabelo?',
        'Cabelo e olhos juntos formam o perfil físico da celebridade.',
    ),
    'comprimento do cabelo': (
        'hair_length',
        'Qual o comprimento do cabelo?',
        'O comprimento do cabelo é uma característica marcante do visual.',
    ),
    'cor dos olhos': (
        'eye_color',
        'Qual a cor dos olhos?',
        'Cabelo e olhos juntos formam o perfil físico da celebridade.',
    ),
    'altura': (
        None,
        'Qual a altura aproximada?',
        'Altura e porte físico juntos formam a silhueta da celebridade.',
    ),
    'porte físico': (
        'build',
        'Qual o porte físico?',
        'Altura e porte físico juntos formam a silhueta da celebridade.',
    ),
    'pelos faciais': (
        'facial_hair',
        'Usa barba, bigode ou cavanhaque?',
        'Pelos faciais compõem o estilo visual, junto com o cabelo.',
    ),
    'marcas visuais': (
        'marks',
        'Alguma marca visual marcante?',
        'Marcas visuais são traços que ajudam a reconhecer alguém de longe.',
    ),
    'meio de atuação': (
        'media',
        'Onde você costuma vê-la?',
        'O meio de atuação define o palco principal (telas, música, esporte...).',
    ),
    'universo ou franquia': (
        'universes',
        'Faz parte de algum universo/franquia?',
        'Fazer parte de uma franquia é uma evidência forte de recomendação.',
    ),
    'prêmio conquistado': (
        'awards',
        'Já ganhou algum desses prêmios?',
        'Prêmios indicam o reconhecimento da carreira da celebridade.',
    ),
}

# the 45 areas are split in smaller questions (SINTA shows long lists with a scroll bar)
DOMAIN_GROUPS = {
    'gênero musical': (
        'Quais gêneros musicais?',
        ['pop', 'rock', 'sertanejo', 'funk', 'MPB', 'samba/pagode', 'rap/hip-hop', 'eletrônica', 'forró/piseiro',
         'gospel', 'K-pop', 'R&B/soul', 'latina/reggaeton', 'country', 'jazz/blues', 'axé', 'bossa nova'],
    ),
    'gênero de filmes e séries': (
        'Quais gêneros de filmes e séries?',
        ['ação', 'comédia', 'drama', 'terror', 'ficção científica', 'fantasia', 'romance', 'super-herói',
         'animação', 'novela', 'suspense', 'infantil'],
    ),
    'esporte': (
        'Qual esporte?',
        ['futebol', 'basquete', 'tênis', 'automobilismo', 'vôlei', 'atletismo', 'natação', 'lutas/MMA',
         'ginástica', 'skate/surfe'],
    ),
    'outras áreas': (
        'Alguma outra área?',
        ['humor', 'jornalismo', 'reality show', 'moda', 'games'],
    ),
}
DOMAIN_VAR = {domain: var for var, (_, domains) in DOMAIN_GROUPS.items() for domain in domains}

HAIR_GROUP = {
    'loiro': 'loiro(a)',
    'preto': 'moreno(a)',
    'castanho': 'moreno(a)',
    'ruivo': 'ruivo(a)',
    'grisalho/branco': 'grisalho(a)',
    'careca/raspado': 'careca',
    'colorido (não natural)': 'cabelo colorido',
}
EYE_GROUP = {
    'azuis': 'olhos claros',
    'verdes': 'olhos claros',
    'cinza': 'olhos claros',
    'castanhos/pretos': 'olhos escuros',
    'mel/avelã': 'olhos escuros',
    'não humanos/outros': 'olhos fantásticos',
}
STAGE = {
    'cinema': 'telas (cinema e TV)',
    'televisão/novelas': 'telas (cinema e TV)',
    'séries de streaming': 'telas (cinema e TV)',
    'teatro': 'telas (cinema e TV)',
    'música': 'palcos musicais',
    'esporte': 'arenas esportivas',
    'internet/redes sociais': 'internet',
    'quadrinhos': 'ficção ilustrada',
    'games': 'ficção ilustrada',
    'anime/mangá': 'ficção ilustrada',
    'literatura': 'ficção ilustrada',
}
GENERATION = {
    'antes de 1970': 'geração clássica',
    '1970-1989': 'geração clássica',
    '1990-1999': 'geração anos 90 e 2000',
    '2000-2009': 'geração anos 90 e 2000',
    '2010-2019': 'geração atual',
    '2020 em diante': 'geração atual',
}
HEIGHT_SHORT = {
    'baixa (até 1,65 m)': 'baixa',
    'média (1,66 m a 1,79 m)': 'de altura média',
    'alta (1,80 m ou mais)': 'alta',
}

# certainty of each kind of evidence (combined by SINTA as c1 + c2 - c1*c2)
# pesos baixos de propósito: o SINTA combina as regras com c1 + c2 - c1*c2, então com pesos altos
# quase todo mundo passa de 90% e o ranking perde a graça
CNF = {
    'universe': 0.30,
    'look': 0.25,
    'silhouette': 0.20,
    'domain': 0.20,
    'hair': 0.18,
    'eyes': 0.18,
    'award': 0.18,
    'mark': 0.18,
    'origin': 0.18,
    'era': 0.18,
    'stage': 0.15,
    'style': 0.15,
    'height': 0.15,
    'build': 0.15,
    'identity': 0.10,
    'generation': 0.10,
}

OVERTURE = [
    'Recomenda celebridades (atores, cantores,',
    'atletas, apresentadores e personagens) a partir',
    'das características físicas, obras e áreas de',
    'atuação que você escolher.',
    '',
    'Marque uma ou mais opções em cada pergunta:',
    'quanto mais coisas combinarem, maior o grau de',
    'confiança da recomendação.',
    'Fontes: Wikipedia, Wikidata e fotos das páginas.',
]


def item_label(item):

    works = ', '.join(item['known_for'][:2])
    label = f"{item['name']} ({works})" if works else item['name']

    # value names are pascal strings, so long labels are cut
    while len(label.encode('cp1252', 'replace')) > 120:
        label = label[:-4] + '...)'

    return label


def known(value):
    return value is not None and value not in NONE_VALUES


def add_questions(b):

    for var, (key, question, why) in QUESTIONS.items():
        if key is None:
            values = [label for _, _, label in HEIGHT_BUCKETS]
        else:
            values = [v for v in CELEBRITY_ENUMS[key] if v not in NONE_VALUES]
        b.variable(var, values, multi=True, question=question, why=[why])

    for var, (question, domains) in DOMAIN_GROUPS.items():
        b.variable(var, domains, multi=True, question=question,
                   why=['A área de atuação liga a celebridade às obras que você gosta.'])


def add_intermediates(b):

    # perfil físico = grupo do cabelo + grupo dos olhos
    b.variable('perfil físico', multi=True)
    for hair, hair_group in HAIR_GROUP.items():
        for eyes, eye_group in EYE_GROUP.items():
            look = f'{hair_group} de {eye_group}'
            b.rule(f'perfil físico: {look}', [('cor do cabelo', hair), ('cor dos olhos', eyes)], [('perfil físico', look, 1.0)])

    # silhueta = altura + porte
    b.variable('silhueta', multi=True)
    for _, _, height in HEIGHT_BUCKETS:
        for build in CELEBRITY_ENUMS['build']:
            if known(build):
                shape = f'{HEIGHT_SHORT[height]} e {build}'
                b.rule(f'silhueta: {shape}', [('altura', height), ('porte físico', build)], [('silhueta', shape, 1.0)])

    b.variable('palco principal', multi=True)
    for media, stage in STAGE.items():
        b.rule(f'palco principal: {stage}', [('meio de atuação', media)], [('palco principal', stage, 1.0)])

    b.variable('geração', multi=True)
    for era, generation in GENERATION.items():
        b.rule(f'geração: {generation}', [('época de destaque', era)], [('geração', generation, 1.0)])

    # estilo visual: barba/bigode com cabelo comprido ou curto dá um estilo próprio
    b.variable('estilo visual', multi=True)
    for facial in ('barba', 'bigode', 'cavanhaque'):
        for length in ('curto', 'médio', 'longo', 'careca/raspado'):
            style = f'{facial} com cabelo {length}'
            b.rule(f'estilo visual: {style}', [('pelos faciais', facial), ('comprimento do cabelo', length)], [('estilo visual', style, 1.0)])
    for length in ('curto', 'médio', 'longo', 'careca/raspado'):
        style = f'rosto liso com cabelo {length}'
        b.rule(f'estilo visual: {style}', [('pelos faciais', 'sem pelos faciais'), ('comprimento do cabelo', length)], [('estilo visual', style, 1.0)])


def item_rules(b, item):

    label = item_label(item)
    name = item['name']

    # toda regra exige o tipo e o gênero escolhidos (um cantor não aparece numa busca por atores)
    identity = [('tipo de celebridade', item['kind'])]
    if known(item['gender']):
        identity.append(('gênero', item['gender']))

    def rule(suffix, premises, cnf):
        b.rule(f'{name}: {suffix}', identity + premises, [(TARGET, label, cnf)])

    rule('identidade', [], CNF['identity'])

    generation = GENERATION[item['era']]
    if known(item['origin']):
        rule('origem', [('origem', item['origin'])], CNF['origin'])
        rule('origem e geração', [('origem', item['origin']), ('geração', generation)], CNF['generation'])
    rule('época', [('época de destaque', item['era'])], CNF['era'])

    # aparência: perfil físico quando cabelo e olhos são conhecidos, senão cada traço sozinho
    hair, eyes = item['hair_color'], item['eye_color']
    if known(hair) and known(eyes):
        look = f'{HAIR_GROUP[hair]} de {EYE_GROUP[eyes]}'
        rule(f'perfil físico', [('perfil físico', look)], CNF['look'])
    if known(hair):
        rule(f'cabelo', [('cor do cabelo', hair)], CNF['hair'])
    if known(eyes):
        rule(f'olhos', [('cor dos olhos', eyes)], CNF['eyes'])

    height = bucket(item.get('height_cm'), HEIGHT_BUCKETS)
    build = item['build']
    if height and known(build):
        rule(f'silhueta', [('silhueta', f'{HEIGHT_SHORT[height]} e {build}')], CNF['silhouette'])
    if height:
        rule(f'altura', [('altura', height)], CNF['height'])
    if known(build):
        rule(f'porte', [('porte físico', build)], CNF['build'])

    length, facial = item['hair_length'], item['facial_hair']
    if known(length) and known(facial) and length != 'não informado':
        prefix = 'rosto liso' if facial == 'sem pelos faciais' else facial
        rule(f'estilo visual', [('estilo visual', f'{prefix} com cabelo {length}')], CNF['style'])
    elif known(length):
        rule(f'cabelo {length}', [('comprimento do cabelo', length)], CNF['style'])

    for mark in item['marks']:
        if known(mark):
            rule(f'{mark}', [('marcas visuais', mark)], CNF['mark'])

    # obras e carreira
    for domain in item['domains']:
        rule(f'{domain}', [(DOMAIN_VAR[domain], domain)], CNF['domain'])
    for stage in sorted({STAGE[m] for m in item['media']}):
        rule(f'{stage}', [('palco principal', stage)], CNF['stage'])
    for universe in item['universes']:
        if known(universe):
            rule(f'{universe}', [('universo ou franquia', universe)], CNF['universe'])
    for award in item['awards']:
        if known(award):
            rule(f'{award}', [('prêmio conquistado', award)], CNF['award'])


def build(items, authors):

    b = KbBuilder('Recomendador de Celebridades', authors, OVERTURE)
    add_questions(b)
    add_intermediates(b)
    b.variable(TARGET, multi=True)

    for item in sorted(items, key=lambda x: x['name']):
        item_rules(b, item)

    b.target(TARGET)
    return b.build()
