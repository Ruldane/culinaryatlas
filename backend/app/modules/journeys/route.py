"""The road around the world, from Paris to Paris, always toward the east.

A journey keeps the countries that have a recipe on the day it starts. The 80 of the ideal
journey come first; their neighbors fill the empty places.
"""

DINNERS = 80

# One long road, from neighbor to neighbor.
ROAD = """
FR BE LU NL GB GG JE IE IM IS FO NO SJ SE DK FI AX EE LV LT PL DE CZ SK AT LI CH IT SM VA MT
SI HR BA RS ME XK AL MK GR CY BG RO MD UA BY HU
TR GE AM AZ RU KZ KG TJ TM UZ AF IR IQ SY LB IL PS JO SA KW BH QA AE OM YE
EG SD SS ET ER DJ SO KE UG RW BI TZ MG MU RE SC KM YT MZ MW ZM ZW BW NA ZA LS SZ
SH AO CD CG GA GQ ST CM CF TD NE NG BJ TG GH CI LR SL GN GW GM SN CV MR ML BF
PK IN NP BT BD LK MV MM TH LA KH VN MY SG BN ID CX CC TL PH TW HK MO CN MN KP KR JP
GU MP PW FM MH NR PG SB VU NC NF AU NZ FJ TO WS WF AS TV KI TK NU CK PF PN
US CA PM GL MX GT BZ SV HN NI CR PA CU JM HT DO PR BS BM TC KY VI VG AI BL MF SX AG KN MS GP
DM MQ LC VC BB GD TT CW BQ AW
CO VE GY SR GF EC PE BO CL AR FK UY PY BR
MA EH DZ TN LY PT GI ES AD MC
""".split()  # noqa: SIM905

IDEAL = frozenset(
    """
    FR NL GB IE IS SE FI LT PL DE CZ CH IT MT HR GR RO UA HU TR GE IR IL LB YE
    EG ET KE TZ MG MU ZA AO CD CM NG GH SN PK IN NP LK BD MM TH KH VN MY SG ID PH CN MN KR JP
    AU NZ FJ US CA MX SV CU JM HT DO TT CO VE EC PE BO CL AR UY BR MA TN PT ES
    """.split()  # noqa: SIM905
)


def plan_road(with_recipes: set[str]) -> list[str]:
    """Choose at most 80 countries that can be cooked, in the order of the road."""
    ready = [code for code in ROAD if code in with_recipes]
    chosen = [code for code in ready if code in IDEAL]
    chosen += [code for code in ready if code not in IDEAL][: DINNERS - len(chosen)]
    kept = set(chosen)
    return [code for code in ROAD if code in kept]
