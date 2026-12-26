import os
import re
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
helps_dir = os.environ.get(
    'PARSED_HELPS_DIR',
    os.path.normpath(os.path.join(SCRIPT_DIR, '..', 'parsed_helps')),
)
output_dir = os.environ.get(
    'WIKI_OUTPUT_DIR',
    os.path.normpath(os.path.join(SCRIPT_DIR, '..', 'app', 'wiki')),
)
output_json = os.path.join(output_dir, 'wikiData.json')

if not os.path.exists(output_dir):
    os.makedirs(output_dir, exist_ok=True)

# Helper to read file content
def read_help_file(filename):
    path = os.path.join(helps_dir, filename)
    if not os.path.exists(path):
        # try lowercase
        path = os.path.join(helps_dir, filename.lower())
    if not os.path.exists(path):
        # try uppercase
        path = os.path.join(helps_dir, filename.upper())
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

# All files in parsed_helps
all_files = set(os.listdir(helps_dir))
used_files = set()

def mark_used(filename):
    filename_lower = filename.lower()
    for f in all_files:
        if f.lower() == filename_lower or f.lower() == filename_lower + '.md':
            used_files.add(f)
            return f
    return None

wiki_structure = []

# Define Mage Spheres Info
spheres_info = [
    {
        'id': 'sphere_correspondence',
        'title': 'Correspondence',
        'desc': 'The Sphere of space, distance, and connectivity.',
        'files': [('Initiate', 'inicor'), ('Apprentice', 'appcor'), ('Disciple', 'discor'), ('Adept', 'adecor'), ('Master', 'mascor')],
        'extra': ['correspondence', 'sevenleaguestride', 'connection']
    },
    {
        'id': 'sphere_entropy',
        'title': 'Entropy',
        'desc': 'The Sphere of chance, decay, order, and chaos.',
        'files': [('Initiate', 'inient'), ('Apprentice', 'appent'), ('Disciple', 'dicent'), ('Adept', 'adeent'), ('Master', 'masent')],
        'extra': ['entropy', 'perceive_entropy']
    },
    {
        'id': 'sphere_forces',
        'title': 'Forces',
        'desc': 'The Sphere of energy, fire, electricity, gravity, and kinetics.',
        'files': [('Initiate', 'inifor'), ('Apprentice', 'appfor'), ('Disciple', 'disfor'), ('Adept', 'adefor'), ('Master', 'masfor')],
        'extra': ['forces', 'cold']
    },
    {
        'id': 'sphere_life',
        'title': 'Life',
        'desc': 'The Sphere of biological organisms, healing, growth, and transformation.',
        'files': [('Initiate', 'inilife'), ('Apprentice', 'applife'), ('Disciple', 'dislife'), ('Adept', 'adelife'), ('Master', 'maslife')],
        'extra': ['life', 'nourish']
    },
    {
        'id': 'sphere_matter',
        'title': 'Matter',
        'desc': 'The Sphere of inanimate objects, materials, and physical structures.',
        'files': [('Initiate', 'inimat'), ('Apprentice', 'appmat'), ('Disciple', 'dismat'), ('Adept', 'ademat'), ('Master', 'masmat')],
        'extra': ['matter', 'destroy', 'destroymatter']
    },
    {
        'id': 'sphere_mind',
        'title': 'Mind',
        'desc': 'The Sphere of thoughts, emotions, telepathy, and mental influence.',
        'files': [('Initiate', 'inimind'), ('Apprentice', 'appmind'), ('Disciple', 'dismind'), ('Adept', 'ademind'), ('Master', 'masmind')],
        'extra': ['mind', 'mindtricks']
    },
    {
        'id': 'sphere_prime',
        'title': 'Prime',
        'desc': 'The Sphere of Quintessence, raw magickal energy, and fundamental reality.',
        'files': [('Initiate', 'inipri'), ('Apprentice', 'apppri'), ('Disciple', 'dispri'), ('Adept', 'adepri'), ('Master', 'maspri')],
        'extra': ['prime']
    },
    {
        'id': 'sphere_spirit',
        'title': 'Spirit',
        'desc': 'The Sphere of the Umbra, spirits, and otherworldly realms.',
        'files': [('Initiate', 'inispi'), ('Apprentice', 'appspi'), ('Disciple', 'disspi'), ('Adept', 'adespi'), ('Master', 'masspi')],
        'extra': ['spirit']
    },
    {
        'id': 'sphere_time',
        'title': 'Time',
        'desc': 'The Sphere of temporal manipulation, speed, and precognition.',
        'files': [('Initiate', 'initime'), ('Apprentice', 'apptime'), ('Disciple', 'distime'), ('Adept', 'adetime'), ('Master', 'mastime')],
        'extra': ['time', 'time_sense']
    }
]

# =========================================================================
# CATEGORY 1: Getting Started & Theme
# =========================================================================
getting_started_category = {
    'name': 'Getting Started & Lore',
    'desc': 'Introduction to Haven, theme and setting, and character creation guides.',
    'groups': []
}

# Newbie Guide
newbie_guide = {
    'id': 'newbie_guide',
    'title': 'Newbie Guide & Basics',
    'type': 'sections',
    'desc': 'Essential instructions for new players.',
    'items': []
}
for name, f_base in [
    ('Welcome', 'SUMMARY'),
    ('Getting Started', 'NEWBIE'),
    ('Basic Help', 'HELP'),
    ('Greeting', 'GREETING'),
    ('Message of the Day', 'MOTD'),
    ('MUD Basics', 'mud'),
    ('Information', 'info'),
    ('Application Guide', 'application'),
    ('Source Materials', 'sources'),
    ('MUD Codebase', 'DIKU'),
    ('Website Info', 'website')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        newbie_guide['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
getting_started_category['groups'].append(newbie_guide)

# =========================================================================
# CATEGORY 2: Vampires (Kindred)
# =========================================================================
# (omitted middle for concise replacement match if needed, but replace tool matches exact text range)

# Lore & Theme
lore_theme = {
    'id': 'lore_theme',
    'title': 'Lore, Setting & History',
    'type': 'sections',
    'desc': 'The history and lore of Haven of the Embraced.',
    'items': []
}
for name, f_base in [
    ('Theme & Lore', 'LORE'),
    ('Game Story', 'STORY')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        lore_theme['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
getting_started_category['groups'].append(lore_theme)

# Travel & Directions
travel_directions = {
    'id': 'travel_directions',
    'title': 'Travel, Maps & Directions',
    'type': 'sections',
    'desc': 'How to navigate between cities and continents.',
    'items': []
}
for name, f_base in [
    ('World Map', 'MAP'),
    ('Hometown System', 'hometown'),
    ('Areas Overview', 'areas'),
    ('Chester (England) Directions', 'chester_directions'),
    ('Copenhagen (Denmark) Directions', 'copenhagen_directions'),
    ('Geneva (Switzerland) Directions', 'geneva_directions')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        travel_directions['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
getting_started_category['groups'].append(travel_directions)

# User Interface & Settings
ui_settings = {
    'id': 'ui_settings',
    'title': 'Interface, Prompts & Colors',
    'type': 'sections',
    'desc': 'Customizing your client experience with colors and prompts.',
    'items': []
}
for name, f_base in [
    ('Color Codes', 'Color'),
    ('Custom Prompts', 'PROMPT'),
    ('Tick System', 'TICK'),
    ('Brief Mode', 'BRIEF'),
    ('Auto Actions', 'AUTO'),
    ('Who Configuration', 'whoconfig'),
    ('Password Change', 'PASSWORD')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        ui_settings['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
getting_started_category['groups'].append(ui_settings)

wiki_structure.append(getting_started_category)


# =========================================================================
# CATEGORY 2: Character Stats & Progression
# =========================================================================
char_stats_category = {
    'name': 'Character Creation & Stats',
    'desc': 'All about your attributes, abilities, backgrounds, and moral paths.',
    'groups': []
}

# Character sheet overview
sheet_overview = {
    'id': 'sheet_overview',
    'title': 'Character Sheet & Creation',
    'type': 'sections',
    'desc': 'Your primary character sheet and how to build a character.',
    'items': []
}
for name, f_base in [
    ('Character Sheet', 'CHARACTER'),
    ('Sheet Mechanics', 'character_sheet'),
    ('Creation Guide', 'creation')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        sheet_overview['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(sheet_overview)

# Attributes Group
attrs_group = {
    'id': 'char_attributes',
    'title': 'Attributes',
    'type': 'sections',
    'desc': 'Physical, Social, and Mental traits of all characters.',
    'items': []
}
for name, f_base in [
    ('Overview', 'ATTRIBUTES'),
    ('Strength', 'STRENGTH'),
    ('Dexterity', 'DEXTERITY'),
    ('Stamina', 'stamina'),
    ('Charisma', 'charisma'),
    ('Manipulation', 'manipulation'),
    ('Appearance', 'appearance'),
    ('Perception', 'perception'),
    ('Intelligence', 'INTELLIGENCE'),
    ('Wits', 'wits'),
    ('Attribute Flags', 'attr_flag')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        attrs_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(attrs_group)

# Abilities Overview & Talents
talents_group = {
    'id': 'char_talents',
    'title': 'Talents',
    'type': 'sections',
    'desc': 'Innate abilities that characters use without training.',
    'items': []
}
for name, f_base in [
    ('Overview', 'ABILITIES'),
    ('Talents Overview', 'TALENTS'),
    ('Alertness', 'ALERTNESS'),
    ('Athletics', 'ATHLETICS'),
    ('Brawl', 'BRAWL'),
    ('Dodge', 'DODGE'),
    ('Empathy', 'EMPATHY'),
    ('Expression', 'expression'),
    ('Intimidation', 'INTIMIDATION'),
    ('Leadership', 'LEADERSHIP'),
    ('Subterfuge', 'SUBTERFUGE')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        talents_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(talents_group)

# Skills
skills_group = {
    'id': 'char_skills',
    'title': 'Skills',
    'type': 'sections',
    'desc': 'Abilities that require study or training to acquire.',
    'items': []
}
for name, f_base in [
    ('Skills Overview', 'SKILLS'),
    ('Archery', 'ARCHERY'),
    ('Crafts', 'CRAFTS'),
    ('Etiquette', 'ETIQUETTE'),
    ('Melee', 'MELEE'),
    ('Performance', 'performance'),
    ('Stealth', 'STEALTH'),
    ('Survival', 'SURVIVAL')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        skills_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(skills_group)

# Knowledges
knowledges_group = {
    'id': 'char_knowledges',
    'title': 'Knowledges',
    'type': 'sections',
    'desc': 'Academic or scholarly pursuits requiring intelligence.',
    'items': []
}
for name, f_base in [
    ('Knowledges Overview', 'KNOWLEDGES'),
    ('Academics', 'ACADEMICS'),
    ('Investigation', 'INVESTIGATION'),
    ('Law', 'LAW'),
    ('Linguistics', 'LINGUISTICS'),
    ('Medicine', 'MEDICINE'),
    ('Occult', 'OCCULT'),
    ('Politics', 'POLITICS'),
    ('Theology', 'THEOLOGY'),
    ('Hearth Wisdom', 'hearth_wisdom')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        knowledges_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(knowledges_group)

# Backgrounds
backgrounds_group = {
    'id': 'char_backgrounds',
    'title': 'Backgrounds',
    'type': 'sections',
    'desc': 'Social ties, wealth, and connections to the mortal and supernatural world.',
    'items': []
}
for name, f_base in [
    ('Overview', 'BACKGROUNDS'),
    ('Allies', 'allies'),
    ('Contacts', 'contacts'),
    ('Fame', 'fame'),
    ('Herd', 'herd'),
    ('Influence', 'influence'),
    ('Mentor', 'mentor'),
    ('Resources', 'resources'),
    ('Retainer', 'retainer')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        backgrounds_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(backgrounds_group)

# Archetypes: Natures and Demeanors
archetypes_group = {
    'id': 'char_archetypes',
    'title': 'Natures & Demeanors',
    'type': 'sections',
    'desc': 'Archetypes defining your character\'s inner self and outer mask.',
    'items': []
}
for name, f_base in [
    ('Nature List', 'naturelist'),
    ('Nature', 'nature'),
    ('Demeanor', 'demeanor')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        archetypes_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
char_stats_category['groups'].append(archetypes_group)

wiki_structure.append(char_stats_category)


# =========================================================================
# CATEGORY 3: Vampire (Kindred) Systems & Powers
# =========================================================================
vampire_category = {
    'name': 'Vampire Systems & Clans',
    'desc': 'Vampire rules, bloodlines, clans, and disciplines.',
    'groups': []
}

# Vampire Overview group
vamp_overview_group = {
    'id': 'vampire_overview',
    'title': 'Kindred Overview',
    'type': 'sections',
    'desc': 'Blood pools, generations, torpor, and roads.',
    'items': []
}
for name, f_base in [
    ('Vampires', 'vampire'),
    ('Blood Systems', 'blood'),
    ('Blood Buff', 'bloodbuff'),
    ('Blood Pool', 'bloodpool'),
    ('Blood Essence', 'bloodessence'),
    ('Vitae', 'vitae'),
    ('Generation', 'generation'),
    ('Torpor', 'TORPOR'),
    ('Ghouls', 'ghoul')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        vamp_overview_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
vampire_category['groups'].append(vamp_overview_group)

# Vampire Clans group
vamp_clans_group = {
    'id': 'vampire_clans',
    'title': 'Clans & Factions',
    'type': 'sections',
    'desc': 'The different Kindred clans of the Dark Ages.',
    'items': []
}
for name, f_base in [
    ('Overview', 'clan'),
    ('High Clans', 'highclan'),
    ('Low Clans', 'lowclan'),
    ('Assamite', 'ASSAMITE'),
    ('Brujah', 'BRUJAH'),
    ('Cappadocian', 'cappadocian'),
    ('Gangrel', 'GANGREL'),
    ('Lasombra', 'LASOMBRA'),
    ('Malkavian', 'MALKAVIAN'),
    ('Nosferatu', 'NOSFERATU'),
    ('Toreador', 'TOREADOR'),
    ('Tremere', 'TREMERE'),
    ('Tzimisce', 'TZIMISCE'),
    ('Ventrue', 'VENTRUE'),
    ('Followers of Set', 'setite')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        vamp_clans_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
vampire_category['groups'].append(vamp_clans_group)

# Vampire Roads
vamp_roads_group = {
    'id': 'vampire_roads',
    'title': 'Paths & Roads of Morality',
    'type': 'sections',
    'desc': 'Paths of enlightenment to keep the Beast at bay.',
    'items': []
}
for name, f_base in [
    ('Road Overview', 'road'),
    ('Road System', 'ROAD'),
    ('Via Adversarius', 'adversarius'),
    ('Via Beast / Feritas', 'beastroad'),
    ('Via Crudelitas', 'crudelitas'),
    ('Via Dolorosa', 'dolorosa'),
    ('Via Erronis', 'erronis'),
    ('Via Feritas', 'feritas'),
    ('Via Humanitatis', 'humanitatis'),
    ('Via Peccati', 'peccati'),
    ('Via Praedator', 'praedator'),
    ('Via Quiritare', 'quiritare'),
    ('Via Regalis', 'regalis'),
    ('Via Tyrannus', 'tyrannus'),
    ('Via Vindicta', 'vindicta'),
    ('Via Voluptarius', 'voluptarius')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        vamp_roads_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
vampire_category['groups'].append(vamp_roads_group)

# Vampire Disciplines (Main files + sub-powers grouped)
disciplines_info = [
    {
        'id': 'disc_animalism',
        'title': 'Animalism',
        'desc': 'Command over the beast within and the animals without.',
        'file': 'ANIMALISM',
        'powers': ['animal', 'beckon', 'share', 'song']
    },
    {
        'id': 'disc_auspex',
        'title': 'Auspex',
        'desc': 'Supernatural sensory perception, aura reading, and telepathy.',
        'file': 'AUSPEX',
        'powers': ['reveal', 'sense', 'aura', 'touch', 'telepathy', 'project', 'auralist']
    },
    {
        'id': 'disc_celerity',
        'title': 'Celerity',
        'desc': 'Uncanny, blinding speed and extra combat actions.',
        'file': 'CELERITY',
        'powers': []
    },
    {
        'id': 'disc_dominate',
        'title': 'Dominate',
        'desc': 'Bending the minds and wills of others to your command.',
        'file': 'DOMINATE',
        'powers': ['command', 'conditioning', 'mesmerize', 'possess', 'forget']
    },
    {
        'id': 'disc_fortitude',
        'title': 'Fortitude',
        'desc': 'Supernatural resilience, allowing vampires to shrug off heavy damage.',
        'file': 'FORTITUDE',
        'powers': []
    },
    {
        'id': 'disc_obfuscate',
        'title': 'Obfuscate',
        'desc': 'The power of disguise, concealment, and mental invisibility.',
        'file': 'OBFUSCATE',
        'powers': ['veil', 'unseenpresence', 'mask', 'vanish', 'cloak']
    },
    {
        'id': 'disc_potence',
        'title': 'Potence',
        'desc': 'Incredible, supernatural physical strength.',
        'file': 'POTENCE',
        'powers': []
    },
    {
        'id': 'disc_presence',
        'title': 'Presence',
        'desc': 'Commanding emotional influence, awe, dread, and adoration.',
        'file': 'PRESENCE',
        'powers': ['awe', 'dread', 'entrance', 'SUMMON', 'majesty']
    },
    {
        'id': 'disc_protean',
        'title': 'Protean',
        'desc': 'Shape-shifting, growing claws, and melding into the earth.',
        'file': 'PROTEAN',
        'powers': ['gleam', 'fang', 'earthmeld', 'form', 'mist']
    },
    {
        'id': 'disc_obtenebration',
        'title': 'Obtenebration',
        'desc': 'Manipulating shadows and darkness to blind and attack.',
        'file': 'OBTENEBRATION',
        'powers': ['shadowplay', 'shroud', 'arms', 'nightshade', 'shadowform', 'noctis']
    },
    {
        'id': 'disc_quietus',
        'title': 'Quietus',
        'desc': 'The silent, blood-acid discipline of the Assamite assassins.',
        'file': 'Quietus',
        'powers': ['silence', 'weakness', 'tasteofdeath', 'behead']
    },
    {
        'id': 'disc_serpentis',
        'title': 'Serpentis',
        'desc': 'The reptilian powers of the Followers of Set.',
        'file': 'serpentis',
        'powers': ['shed']
    },
    {
        'id': 'disc_thaumaturgy',
        'title': 'Thaumaturgy',
        'desc': 'The rigid, formulaic blood magick of Clan Tremere.',
        'file': 'THAUMATURGY',
        'powers': ['caeli', 'dagon', 'regalis', 'penaculum']
    },
    {
        'id': 'disc_vicissitude',
        'title': 'Vicissitude',
        'desc': 'Fleshcrafting and bonecrafting, altering physical forms.',
        'file': 'VICISSITUDE',
        'powers': ['malleable', 'transmogrify', 'rend', 'zulo', 'ascendancy', 'chiropteranmarauder']
    },
    {
        'id': 'disc_mortis',
        'title': 'Mortis',
        'desc': 'The death magick and corpse manipulation of the Cappadocians.',
        'file': 'MORTIS',
        'powers': ['masque', 'blight', 'resurrect', 'animate', 'blackdeath', 'corpsegift', 'corpsemonster', 'arise', 'grave']
    },
    {
        'id': 'disc_sanguinus',
        'title': 'Sanguinus',
        'desc': 'The hive-mind blood discipline of the Blood Brothers.',
        'file': 'sanguinus',
        'powers': []
    },
    {
        'id': 'disc_chimerstry',
        'title': 'Chimerstry',
        'desc': 'The art of creating sensory illusions and phantasms.',
        'file': 'chimerstry',
        'powers': ['ignisfatuus', 'fatamorgana', 'apparition', 'permanency', 'horridreality']
    },
    {
        'id': 'disc_mutationis',
        'title': 'Mutationis',
        'desc': 'The shapeshifting discipline of Clan Tzimisce.',
        'file': 'mutationis',
        'powers': []
    }
]

for info in disciplines_info:
    group = {
        'id': info['id'],
        'title': info['title'] + ' Discipline',
        'type': 'tabs',
        'desc': info['desc'],
        'items': []
    }
    
    f_actual = mark_used(info['file'])
    if f_actual:
        group['items'].append({'title': 'Overview', 'filename': f_actual, 'content': read_help_file(f_actual)})
        
    for p_base in info['powers']:
        f_actual = mark_used(p_base)
        if f_actual:
            content = read_help_file(f_actual)
            p_name = p_base
            m = re.search(r'# (.*)', content)
            if m:
                p_name = m.group(1).strip()
            group['items'].append({'title': p_name.capitalize(), 'filename': f_actual, 'content': content})
            
    vampire_category['groups'].append(group)

# Add generic discipline helper files
extra_vamp_helps = {
    'id': 'vampire_extra_helps',
    'title': 'Extra Disciplines & Powers',
    'type': 'sections',
    'desc': 'Other discipline guides and blood powers.',
    'items': []
}
for name, f_base in [
    ('Discipline Overview', 'discipline'),
    ('Vigor Power', 'Vigor'),
    ('Blood Curse', 'bloodcurse'),
    ('Adrenalin Buff', 'adren'),
    ('Glower Power', 'glower'),
    ('Drain Vitae', 'drain'),
    ('Wither Power', 'wither')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        extra_vamp_helps['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
if extra_vamp_helps['items']:
    vampire_category['groups'].append(extra_vamp_helps)

wiki_structure.append(vampire_category)


# =========================================================================
# CATEGORY 4: Werewolf (Garou) Systems & Gifts
# =========================================================================
werewolf_category = {
    'name': 'Werewolf (Garou)',
    'desc': 'Garou auspices, tribes, forms, gifts, and the Umbra.',
    'groups': []
}

# Werewolf Overview group
garou_overview_group = {
    'id': 'garou_overview',
    'title': 'Garou Overview',
    'type': 'sections',
    'desc': 'Introduction to Werewolves, Breeds, and Forms.',
    'items': []
}
for name, f_base in [
    ('Garou', 'GAROU'),
    ('Race Details', 'race'),
    ('Homid Form', 'HOMID'),
    ('Crinos Form', 'CRINOS'),
    ('Lupus Form', 'LUPUS'),
    ('Shifts System', 'SHIFTS'),
    ('Shed Skin', 'SKIN')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        garou_overview_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
werewolf_category['groups'].append(garou_overview_group)

# Werewolf Auspices
garou_auspices_group = {
    'id': 'garou_auspices',
    'title': 'Auspices',
    'type': 'tabs',
    'desc': 'The phase of the moon under which a Garou is born.',
    'items': []
}
for name, f_base in [
    ('Overview', 'AUSPICE'),
    ('Ragabash', 'RAGABASH'),
    ('Theurge', 'THEURGE'),
    ('Philodox', 'PHILODOX'),
    ('Galliard', 'GALLIARD'),
    ('Ahroun', 'AHROUN')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        garou_auspices_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
werewolf_category['groups'].append(garou_auspices_group)

# Werewolf Tribes
garou_tribes_group = {
    'id': 'garou_tribes',
    'title': 'Tribes',
    'type': 'tabs',
    'desc': 'The social and spiritual organizations of the Garou.',
    'items': []
}
for name, f_base in [
    ('Overview', 'TRIBES'),
    ('Black Furies', 'Black_Furies'),
    ('Get of Fenris', 'Get_of_Fenris'),
    ('Silver Fangs', 'Silver_Fangs'),
    ('Stargazers', 'Stargazers')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        garou_tribes_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
werewolf_category['groups'].append(garou_tribes_group)

# Werewolf Renown & Ranks
garou_renown_group = {
    'id': 'garou_renown',
    'title': 'Renown & Ranks',
    'type': 'sections',
    'desc': 'The progression of rank and renown among Garou.',
    'items': []
}
for name, f_base in [
    ('Renown', 'RENOWN'),
    ('Glory', 'glory'),
    ('Honor', 'honor'),
    ('Wisdom', 'wisdom'),
    ('Rank Overview', 'rank'),
    ('Rank Chart', 'rank_chart'),
    ('Cub', 'cub'),
    ('Cliath', 'cliath'),
    ('Fostern', 'fostern'),
    ('Athro', 'athro'),
    ('Elder', 'elder')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        garou_renown_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
werewolf_category['groups'].append(garou_renown_group)

# Werewolf Gifts & Umbra
garou_gifts_group = {
    'id': 'garou_gifts',
    'title': 'Gifts & The Umbra',
    'type': 'tabs',
    'desc': 'Spiritual blessings from Gaia and the spirit world.',
    'items': []
}
for name, f_base in [
    ('Gifts Overview', 'GIFTS'),
    ('Breath of the Wyld', 'breathofthewyld'),
    ('Call of the Wyld', 'callofthewyld'),
    ('Visage of Fenris', 'visageoffenris'),
    ('Life Gift', 'lifegift'),
    ('Talons of the Beast', 'talonsofthebeast'),
    ('Sense Spirit', 'sensespirit'),
    ('Call Spirit', 'call_spirit'),
    ('Umbra Overview', 'umbra'),
    ('Gauntlet', 'gauntlet'),
    ('Gauntlet Chart', 'gauntlet_chart'),
    ('Control Gauntlet', 'control_gauntlet'),
    ('Fetish', 'fetish'),
    ('Pack Tactics', 'pack_tactics')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        garou_gifts_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
werewolf_category['groups'].append(garou_gifts_group)

wiki_structure.append(werewolf_category)


# =========================================================================
# CATEGORY 5: Mage (Willworkers) Systems & Magick
# =========================================================================
mage_spheres_category = {
    'name': 'Mage Spheres of Magick',
    'desc': 'The nine Spheres that define a Mage\'s control over reality.',
    'groups': []
}

# Mage Overview group
mage_overview_group = {
    'id': 'mage_overview',
    'title': 'Magick Overview',
    'type': 'sections',
    'desc': 'Introduction to Willworking, Arete, Paradox, and Rotes.',
    'items': []
}
for name, f_base in [
    ('Overview', 'MAGE'),
    ('Magick', 'MAGICK'),
    ('Arete', 'ARETE'),
    ('Avatar', 'AVATAR'),
    ('Paradigm', 'Paradigm'),
    ('Paradox', 'PARADOX'),
    ('Paradoxi', 'paradoxi'),
    ('Quintessence', 'QUINTESSENCE'),
    ('Tass', 'TASS'),
    ('Spheres Overview', 'SPHERES'),
    ('Rotes', 'ROTES'),
    ('Rote: Prime Sense', 'rote_primesense'),
    ('Rote: Quintessence Bolt', 'rote_quintessencebolt'),
    ('Rote: Time Alteration', 'rote_timealteration')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        mage_overview_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
mage_spheres_category['groups'].append(mage_overview_group)

# Mage Traditions group
mage_traditions_group = {
    'id': 'mage_traditions',
    'title': 'Traditions & Factions',
    'type': 'sections',
    'desc': 'The Mage traditions of the Council of Nine.',
    'items': []
}
for name, f_base in [
    ('Traditions Overview', 'TRADITIONS'),
    ('Akashic Brotherhood', 'Akashic'),
    ('Order of Hermes', 'orderofhermes'),
    ('Verbena', 'verbena')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        mage_traditions_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
mage_spheres_category['groups'].append(mage_traditions_group)

# Mage Spheres (Grouped Initiate to Master)
for info in spheres_info:
    group = {
        'id': info['id'],
        'title': info['title'] + ' Sphere',
        'type': 'tabs',
        'desc': info['desc'],
        'items': []
    }
    
    overview_file = mark_used(info['title'])
    if overview_file:
        group['items'].append({'title': 'Overview', 'filename': overview_file, 'content': read_help_file(overview_file)})
    
    for level_name, f_base in info['files']:
        f_actual = mark_used(f_base)
        if f_actual:
            group['items'].append({'title': level_name, 'filename': f_actual, 'content': read_help_file(f_actual)})
            
    for extra_base in info['extra']:
        if extra_base.lower() != info['title'].lower():
            f_actual = mark_used(extra_base)
            if f_actual:
                group['items'].append({'title': extra_base.capitalize(), 'filename': f_actual, 'content': read_help_file(f_actual)})
                
    mage_spheres_category['groups'].append(group)

wiki_structure.append(mage_spheres_category)


# =========================================================================
# CATEGORY 6: Rules & Policies
# =========================================================================
policies_category = {
    'name': 'Rules & Policies',
    'desc': 'Global game rules, guidelines, naming conventions, and player conduct.',
    'groups': []
}

policies_group = {
    'id': 'game_policies',
    'title': 'Policies & Guidelines',
    'type': 'sections',
    'desc': 'The administrative rules of Haven of the Embraced.',
    'items': []
}
for name, f_base in [
    ('Policy Index', 'POLICY_INDEX'),
    ('General Rules', 'RULES'),
    ('Naming Policy', 'POLICIES_NAMES'),
    ('Multiplaying', 'POLICIES_MULTIPLAYING'),
    ('Public Channels', 'POLICIES_PUBLICCHANNELS'),
    ('Harassment Rules', 'POLICIES_HARASSMENT'),
    ('Elder / Leadership', 'POLICIES_ELDER'),
    ('Roleplaying Rules', 'POLICIES_ROLEPLAYING'),
    ('Player Killing (PK)', 'POLICIES_PK'),
    ('Alternative PK', 'POLICIES_ALT_PK'),
    ('Trigger Scripts', 'POLICIES_TRIGGERS'),
    ('Miscellaneous', 'POLICIES_MISC'),
    ('Harassment Help', 'harassment'),
    ('Names Help', 'names')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        policies_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
policies_category['groups'].append(policies_group)

wiki_structure.append(policies_category)


# =========================================================================
# CATEGORY 7: Systems & Mechanics (Combat, Actions, Progression)
# =========================================================================
systems_category = {
    'name': 'Systems & Mechanics',
    'desc': 'Character progression, Virtues, Willpower, combat, and actions.',
    'groups': []
}

# Paths & Virtues
virtues_paths = {
    'id': 'virtues_paths',
    'title': 'Virtues & Moral Paths',
    'type': 'sections',
    'desc': 'Virtues, Willpower, Humanity, and Paths of Enlightenment.',
    'items': []
}
for name, f_base in [
    ('Virtues Overview', 'VIRTUES'),
    ('Conscience', 'conscience'),
    ('Self Control', 'self'),
    ('Courage', 'courage'),
    ('Humanity', 'HUMANITY'),
    ('Humanitatis', 'humanitatis'),
    ('Willpower', 'WILLPOWER')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        virtues_paths['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
systems_category['groups'].append(virtues_paths)

# Progression
prog_group = {
    'id': 'char_progression',
    'title': 'Experience & Progression',
    'type': 'sections',
    'desc': 'Gaining experience, training, freebies, and remorting.',
    'items': []
}
for name, f_base in [
    ('Progression', 'progression'),
    ('Experience', 'EXPERIENCE'),
    ('Freebie Points', 'freebie'),
    ('Train Command', 'TRAIN'),
    ('Practice', 'PRACTICE'),
    ('Advance', 'ADVANCE'),
    ('Remorting (Prestige)', 'REMORT'),
    ('Knights Renown', 'knights-renown'),
    ('Knights Training', 'knights-training'),
    ('Quest Points', 'quest_points'),
    ('XP Deductions', 'Deductions')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        prog_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
systems_category['groups'].append(prog_group)

# Combat
combat_group = {
    'id': 'combat_systems',
    'title': 'Combat & Damage',
    'type': 'sections',
    'desc': 'How combat works, weapons, damage types, and wounds.',
    'items': []
}
for name, f_base in [
    ('Combat Overview', 'combat'),
    ('Melee Combat', 'MELEE'),
    ('Archery', 'ARCHERY'),
    ('Brawling', 'BRAWL'),
    ('Dodge Action', 'DODGE'),
    ('Parrying', 'PARRY'),
    ('Disarming', 'disarm'),
    ('Kick Attack', 'KICK'),
    ('Trip Command', 'trip'),
    ('Backstabbing', 'BACKSTAB'),
    ('Headbutt', 'HEADBUTT'),
    ('Berserk State', 'BERSERK'),
    ('Damage Chart', 'Damage_Chart'),
    ('Damage Dice', 'DAMDICE'),
    ('Weapon Dice', 'WEAPON_DICE'),
    ('Weapon Skills', 'weapon_skills'),
    ('Envenom', 'ENVENOM'),
    ('Enhanced Damage', 'ENHANCED DAMAGE'),
    ('Wounds & Death', 'DEATH'),
    ('Health & Healing', 'HEALTH'),
    ('Bandaging', 'BANDAGE')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        combat_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
systems_category['groups'].append(combat_group)

# General Commands
commands_group = {
    'id': 'general_commands',
    'title': 'Gameplay Commands',
    'type': 'sections',
    'desc': 'Basic commands for navigation, items, and communication.',
    'items': []
}
for name, f_base in [
    ('Looking', 'look'),
    ('Examine', 'EXAMINE'),
    ('Directions', 'directions'),
    ('Exits Overview', 'EXIT'),
    ('Exits Command', 'EXITS'),
    ('Open', 'OPEN'),
    ('Drop', 'drop'),
    ('Get', 'get'),
    ('Hold', 'HOLD'),
    ('Outfit', 'OUTFIT'),
    ('Buying Items', 'BUY'),
    ('Comparing Items', 'COMPARE'),
    ('Considering Mobs', 'CONSIDER'),
    ('Gold & Currency', 'GOLD'),
    ('Bank System', 'bank'),
    ('Commerce', 'commerce'),
    ('Equipment', 'EQUIPMENT'),
    ('Hiding', 'HIDE'),
    ('Stealth Command', 'STEALTH'),
    ('LGD Command', 'LGD'),
    ('Quit Game', 'QUIT'),
    ('Resting', 'REST'),
    ('Suicide Command', 'SUICIDE'),
    ('Wimpy Mode', 'WIMPY'),
    ('Channels', 'channels'),
    ('Global Shout', 'shout'),
    ('OOCS Command', 'OOCS'),
    ('Alias System', 'ALIAS'),
    ('AFK Toggle', 'AFK'),
    ('Socials', 'SOCIALS'),
    ('Note System', 'NOTE'),
    ('Letter System', 'letter'),
    ('Disconnecting', 'DISCONNECT'),
    ('Who Config', 'whoconfig'),
    ('Who List', 'WHO'),
    ('Whois Query', 'WHOIS'),
    ('North Movement', 'NORTH'),
    ('Recall Command', 'RECALL'),
    ('Where Command', 'WHERE'),
    ('Mwhere Command', 'MWHERE'),
    ('Pray Command', 'PRAY'),
    ('Stealing', 'STEAL'),
    ('Peeking', 'PEEK'),
    ('Lockpicking', 'PICK')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        commands_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
systems_category['groups'].append(commands_group)

# Items & Equipment Types
items_group = {
    'id': 'items_equipment',
    'title': 'Items & Equipment',
    'type': 'sections',
    'desc': 'Understanding different item types, armor, scrolls, and magic items.',
    'items': []
}
for name, f_base in [
    ('Item: Armor', 'ITEM_ARMOR'),
    ('Item: Container', 'ITEM_CONTAINER'),
    ('Item: Drink', 'ITEM_DRINK'),
    ('Item: Food', 'ITEM_FOOD'),
    ('Item: Light Source', 'ITEM_LIGHT'),
    ('Item: Money', 'ITEM_MONEY'),
    ('Item: Scroll/Potion/Pill', 'ITEM_SCROLL_POTION_PILL'),
    ('Item: Staff/Wand', 'ITEM_STAFF_WAND'),
    ('Item: Weapon', 'ITEM_WEAPON'),
    ('Armor Guide', 'ARMOR'),
    ('Wands Guide', 'WANDS'),
    ('Scrolls Guide', 'SCROLL')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        items_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
systems_category['groups'].append(items_group)

wiki_structure.append(systems_category)


# =========================================================================
# CATEGORY 8: Spells & Common Magic
# =========================================================================
spells_category = {
    'name': 'Common Spells & Magics',
    'desc': 'Spells, rituals, potions, and scrolls available to characters.',
    'groups': []
}

spells_group = {
    'id': 'common_spells',
    'title': 'Spells & Rituals',
    'type': 'sections',
    'desc': 'List of active spell commands.',
    'items': []
}
for name, f_base in [
    ('Spells Overview', 'spell'),
    ('Dispel Magic', 'DISPEL MAGIC'),
    ('Call Lightning', 'CALL LIGHTNING'),
    ('Cause Light Wounds', 'CAUSE LIGHT'),
    ('Create Food', 'CREATE FOOD'),
    ('Create Spring', 'CREATE SPRING'),
    ('Create Water', 'CREATE WATER'),
    ('Cure Blindness', 'CURE BLINDNESS'),
    ('Cure Light Wounds', 'CURE LIGHT'),
    ('Cure Poison', 'CURE POISON'),
    ('Curse Spell', 'CURSE'),
    ('Ray of Truth', 'RAY OF TRUTH'),
    ('Remove Curse', 'REMOVE CURSE'),
    ('Healer Path', 'HEALER'),
    ('Haste', 'HASTE'),
    ('Slow', 'SLOW'),
    ('Bless Spell', 'BLESS'),
    ('Blindness Spell', 'BLINDNESS'),
    ('Poison Spell', 'POISON'),
    ('Teleportation', 'TELEPORT'),
    ('Summoning', 'SUMMON'),
    ('Prayer Help', 'PRAYER')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        spells_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
spells_category['groups'].append(spells_group)

wiki_structure.append(spells_category)


# =========================================================================
# CATEGORY 9: Staff & Building (OLC)
# =========================================================================
staff_category = {
    'name': 'Staff & OLC Building',
    'desc': 'Wizards, building areas, OLC commands, and immortal powers.',
    'groups': []
}

staff_group = {
    'id': 'olc_commands',
    'title': 'OLC & Immortal Powers',
    'type': 'sections',
    'desc': 'Commands and instructions for MUD builders and administrators.',
    'items': []
}
for name, f_base in [
    ('Area Editing (Aedit)', 'AEDIT'),
    ('Room Editing (Redit)', 'REDIT'),
    ('Object Editing (Oedit)', 'OEDIT'),
    ('Mob Editing (Medit)', 'MEDIT'),
    ('OLC Overview', 'OLC'),
    ('Resets System', 'RESETS'),
    ('Vnum Query', 'VNUM'),
    ('Load Object/Mob', 'LOAD'),
    ('Force Command', 'FORCE'),
    ('Goto Room', 'GOTO'),
    ('Transfer Mob/Player', 'TRANSFER'),
    ('Restore Stats', 'RESTORE'),
    ('Purge Room', 'PURGE'),
    ('Slay Mob/Player', 'SLAY'),
    ('Log Command', 'LOG'),
    ('Wizhelp List', 'WIZHELP'),
    ('Wizlist Staff', 'WIZLIST'),
    ('Wizlock MUD', 'WIZLOCK'),
    ('Wiznet Toggle', 'WIZNET'),
    ('Builders Guide', 'builders'),
    ('Immortal Titles', 'IMM_TITLES'),
    ('Incognito Command', 'INCOGNITO'),
    ('Holylight Sight', 'HOLYLIGHT'),
    ('Smote Command', 'SMOTE'),
    ('Sockets Query', 'SOCKETS'),
    ('Stat View', 'STAT'),
    ('String Edit', 'STRING'),
    ('Switch Mob', 'SWITCH'),
    ('Trust Command', 'TRUST'),
    ('Visible Toggle', 'VISIBLE'),
    ('Reboot Server', 'REBOOT'),
    ('Immortals Overview', 'IMotd'),
    ('Mob Programs (IfChecks)', 'ifchecks'),
    ('Mob Programs (Conditionals)', 'conditionals'),
    ('Builder Apply Decor', 'adecor'),
    ('Builder Add Apply', 'addapply'),
    ('Object Extras Chart', 'obj_extra_chart'),
    ('Help Editor (Hedit)', 'hedit'),
    ('Skill Mapping Config', 'skill_map'),
    ('Skillmap Overview', 'skillmap')
]:
    f_actual = mark_used(f_base)
    if f_actual:
        staff_group['items'].append({'title': name, 'filename': f_actual, 'content': read_help_file(f_actual)})
staff_category['groups'].append(staff_group)

wiki_structure.append(staff_category)


# =========================================================================
# CATEGORY 10: Misc Reference (Leftovers)
# =========================================================================
misc_category = {
    'name': 'Misc Reference',
    'desc': 'Other files and technical references.',
    'groups': []
}

misc_group = {
    'id': 'misc_reference',
    'title': 'Miscellaneous Files',
    'type': 'sections',
    'desc': 'All other uncategorized MUD help files.',
    'items': []
}

leftover_count = 0
for f in sorted(list(all_files)):
    if f not in used_files:
        content = read_help_file(f)
        if content:
            title = os.path.splitext(f)[0]
            misc_group['items'].append({'title': title, 'filename': f, 'content': content})
            leftover_count += 1

if misc_group['items']:
    misc_category['groups'].append(misc_group)
    wiki_structure.append(misc_category)

with open(output_json, 'w', encoding='utf-8') as f:
    json.dump(wiki_structure, f, indent=2, ensure_ascii=False)

print(f"Compilation complete! Structured {len(wiki_structure)} categories.")
print(f"Total files in parsed_helps: {len(all_files)}")
print(f"Total used files: {len(used_files)}")
print(f"Total leftover files grouped in Misc: {leftover_count}")
