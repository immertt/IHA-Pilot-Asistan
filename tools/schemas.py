"""
Gemini API'ye gönderilecek araç (function) tanımları.
Bu sadece bir SÖZLEŞME — LLM burada ismi görüp "bunu çağırmak istiyorum"
diyebilir, ama gerçek çalıştırma agent/orchestrator.py'da olacak.
"""

GET_TELEMETRY = {
    "name": "get_telemetry",
    "description": (
        "Aracın o anki durumunu döndürür: konum, irtifa, batarya yüzdesi, "
        "uçuş modu ve havada olup olmadığı. Kullanıcı 'durumun ne', "
        "'neredesin', 'bataryan kaç' gibi bir şey sorduğunda bu aracı kullan."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": [],
    },
}

TAKEOFF = {
    "name": "takeoff",
    "description": (
        "Aracı belirtilen irtifaya kaldırır. Kullanıcı 'kalk', 'havalan', "
        "'X metreye çık' gibi bir komut verdiğinde kullan. Hedef irtifa "
        "komutta açıkça belirtilmemişse bu aracı çağırma, önce kullanıcıdan "
        "netleştirme iste."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "target_altitude": {
                "type": "NUMBER",
                "description": "Hedef irtifa, metre cinsinden.",
            },
        },
        "required": ["target_altitude"],
    },
}

LAND = {
    "name": "land",
    "description": "Aracı bulunduğu konuma indirir. Kullanıcı 'in', 'iniş yap' dediğinde kullan.",
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": [],
    },
}

RETURN_TO_HOME = {
    "name": "return_to_home",
    "description": (
        "Aracı başlangıç (home) noktasına döndürüp indirir. Kullanıcı "
        "'eve dön', 'başlangıç noktasına git' dediğinde kullan."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {},
        "required": [],
    },
}

GO_TO = {
    "name": "go_to",
    "description": (
        "Aracı belirtilen (x, y) noktasına, belirtilen irtifada uçurur. "
        "Araç havada olmalı. Kullanıcı belirli bir koordinat veya nokta "
        "verdiğinde kullan."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "x": {"type": "NUMBER", "description": "Hedef X koordinatı."},
            "y": {"type": "NUMBER", "description": "Hedef Y koordinatı."},
            "altitude": {"type": "NUMBER", "description": "Hedef irtifa, metre cinsinden."},
        },
        "required": ["x", "y", "altitude"],
    },
}

ALL_TOOLS = [GET_TELEMETRY, TAKEOFF, LAND, RETURN_TO_HOME, GO_TO]