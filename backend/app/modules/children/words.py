"""The words, in English and French, that the rules look for."""

import re


def _any(*parts: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{'|'.join(parts)})", re.IGNORECASE)


# They hold a word of heat or of iron, and nothing hot or sharp.
HARMLESS = _any(
    r"baking (?:powder|soda|sheet|tray|paper|dish|tin|pan)",
    r"brown(?:ed)? (?:sugar|rice|butter|bread|flour)",
    r"cookies?\b",
    r"(?:cake|loaf|springform|muffin|tart|sheet) (?:pan|tin)s?",
    r"(?:hot|chil(?:l?i|e)) (?:sauce|powder|flakes|paste)",
    r"fried (?:onions|shallots)",
    r"room temperature",
    r"(?:chicken|beef|fish|veal|crab|meat|shrimp|oyster) (?:stock|broth|sauce|bouillon|paste)",
    r"goats?\W? cheese",
    r"cocoa powder",
    r"levure chimique",
    r"papier cuisson",
    r"sucre roux",
)

DANGERS = {
    "burning": _any(
        r"deep[- ]?f(?:ry|ried|rying)",
        r"flamb",
        r"caramel",
        r"hot (?:oil|fat|syrup|sugar)",
        r"(?:boil|melt|cook|heat)\w* the (?:sugar|syrup)",
        r"pressure[- ]cook",
        r"blow ?torch",
        r"shallow[- ]fry",
        r"fri(?:re|teuse|ture)\b",
        r"huile (?:chaude|bouillante)",
        r"cocotte[- ]minute",
        r"chalumeau",
    ),
    "oven": _any(
        r"oven", r"bak(?:e|ed|ing)\b", r"roast", r"broil", r"four\b", r"enfourn", r"r[ôo]ti"
    ),
    "heat": _any(
        r"heat", r"cook", r"boil", r"simmer", r"fr(?:y|ied|ying)\b", r"saut[ée]", r"sear", r"grill",
        r"toast", r"brown", r"steam", r"poach", r"blanch", r"brais", r"stew\b", r"melt", r"scald",
        r"hot\b", r"skillet", r"wok", r"(?:sauce)?pans?\b", r"pots?\b", r"stove",
        r"flame",
        r"deglaz", r"soften the", r"sweat", r"wilt", r"render",
        r"until (?:golden|crisp)", r"reduc", r"drain the pasta", r"griddle", r"ember", r"charcoal",
        r"cui(?:re|s|t|sson|sez)", r"chauff", r"bouill", r"mijot", r"po[êe]le", r"casserole",
        r"dor(?:er|ez)", r"revenir", r"griller", r"vapeur", r"fond(?:re|ez|u)\b", r"feu\b",
        r"r[ée]dui",
        r"chaude?s?\b", r"marmite",
    ),
    "chili": _any(r"chil(?:i|li|e)(?:e?s)?\b", r"scotch bonnet", r"habanero", r"piments?\b"),
    "knife": _any(
        r"chop", r"slic", r"dic(?:e|ed|ing)\b", r"minc", r"cut", r"carv", r"julienne", r"trim",
        r"peel",
        r"grat(?:e|ed|ing)\b", r"zest", r"shred", r"core\b", r"halve", r"quarter", r"score\b",
        r"kni(?:fe|ves)",
        r"scissors", r"skewer", r"fillet", r"debone", r"pit the", r"open the (?:tin|can)",
        r"shuck", r"crush",
        r"hach", r"[ée]minc", r"coup(?:er|ez|e)\b", r"tranch", r"[ée]pluch", r"pel(?:er|ez)",
        r"r[âa]p",
        r"cisel", r"taill", r"couteau", r"d[ée]noyaut",
    ),
    "machine": _any(
        r"blend", r"food processor", r"mixer", r"pur[ée]e", r"process\b", r"puls(?:e|ing)\b",
        r"grind", r"liquidi[sz]e",
        r"mandoline?", r"pasta machine",
        r"mix(?:er|ez)\b(?! (?:the|in|with|well|until|all|and|to))",
        r"robot", r"moulin", r"batteur",
    ),
    # Cooked or not, the words rarely tell.
    "raw": _any(
        r"meat", r"chicken", r"pork", r"beef", r"lamb\b", r"mutton", r"goat\b", r"veal", r"rabbit",
        r"duck", r"turkey", r"goose", r"oxtail", r"livers?\b", r"tripe", r"sausage", r"bacon",
        r"ribs?\b", r"blood\b", r"bones?\b", r"steaks?\b", r"carcass",
        r"fish", r"cod\b", r"salmon", r"tuna", r"squid", r"octopus", r"clams?\b", r"mussel",
        r"oyster", r"shrimp", r"prawn", r"crab", r"lobster", r"conch", r"snail", r"sardine",
        r"mackerel", r"herring", r"trout", r"viande", r"poulet", r"porc\b", r"b(?:œ|oe)uf",
        r"agneau", r"veau", r"lapin", r"canard", r"dinde", r"poisson", r"crevette", r"moules?\b",
        r"calamar", r"saumon", r"thon\b", r"cabillaud", r"saucisse",
    ),
    "egg": _any(r"eggs?\b", r"yolks?\b", r"egg whites?", r"(?:œ|oe)ufs?\b", r"jaunes?\b"),
}  # fmt: skip

# A step that cools for real, and not for five minutes.
COLD = _any(
    r"cool(?:s|ed)? (?:it )?(?:completely|down completely)", r"completely cool", r"cold\b",
    r"to room temperature", r"chill", r"refrigerat", r"fridge", r"freez", r"overnight",
    r"refroid(?:ir|i|issez)(?! (?:un peu|l[ée]g[èe]rement|\d))", r"r[ée]frig", r"au frais",
    r"une nuit",
)  # fmt: skip
# Another bowl, that never saw the fire.
APART = re.compile(
    r"^\W*(?:meanwhile,? |then,? )?in (?:a|another)\b[^.,]{0,25}\bbowl"
    r"|\b(?:mix|whisk|beat|combine|stir together)\b[^.]{0,80}\bin (?:a|another)\b[^.,]{0,25}\bbowl"
    r"|\bdans un (?:autre )?(?:grand |petit )?(?:bol|saladier)\b",
    re.IGNORECASE,
)
MOVED = _any(r"transfer", r"drain", r"ladle", r"strain", r"tip", r"vers(?:er|ez)", r"[ée]goutt")
TABLE = _any(
    r"serve", r"garnish", r"sprinkle", r"decorate", r"dust with", r"top with", r"scatter",
    r"serv(?:ir|ez)", r"parsem", r"d[ée]cor", r"saupoudr",
)  # fmt: skip

JOBS = {
    "wash": _any(r"wash", r"rins", r"lav(?:er|ez)", r"soak", r"tremp"),
    "tear": _any(r"tear", r"pluck", r"pick the leaves", r"d[ée]chir", r"effeuill"),
    "mix": _any(
        r"mix", r"stir", r"combin", r"toss", r"blend together", r"m[ée]lang", r"remu", r"incorpor"
    ),
    "pour": _any(
        r"pour", r"add", r"put", r"place", r"drizzle", r"vers(?:er|ez)", r"ajout", r"mett"
    ),
    "sprinkle": _any(
        r"sprinkl", r"salt the", r"season", r"scatter", r"dust", r"garnish", r"decorat",
        r"serve", r"parsem",
        r"saupoudr", r"assaisonn", r"d[ée]cor", r"serv(?:ir|ez)",
    ),
    "mash": _any(r"mash", r"press", r"squeez", r"[ée]cras", r"press(?:er|ez)"),
    "knead": _any(r"knead", r"p[ée]tri"),
    "shape": _any(
        r"shap", r"roll", r"form\b", r"flatten", r"fa[çc]onn", r"[ée]tal", r"form(?:er|ez)"
    ),
    "spread": _any(
        r"spread", r"coat", r"brush", r"butter", r"tartin", r"enrob", r"badigeonn", r"beurr"
    ),
    "cover": _any(r"cover", r"rest\b", r"rise\b", r"wrap", r"couvr", r"repos", r"lev(?:er|ez)"),
    "measure": _any(r"measur", r"weigh", r"divide", r"mesur", r"pes(?:er|ez)"),
    "sift": _any(r"sift", r"tamis"),
    "whisk": _any(r"whisk", r"beat", r"whip", r"fouett", r"batt(?:re|ez)"),
    "egg": _any(r"(?:crack|break) (?:the |in )*eggs?", r"cass(?:er|ez) les [œo]"),
    "fold": _any(r"fold", r"pli(?:er|ez)"),
    "fill": _any(r"fill", r"stuff", r"pipe\b", r"garni(?:r|ssez)", r"farc"),
}  # fmt: skip
