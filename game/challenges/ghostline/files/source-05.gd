const ROADS := [
    "Anchor Way", "Ballast Row", "Beacon Road", "Breakwater",
    "Buoy Street", "Cable Street", "Capstan Way", "Chandler Row",
    "Coal Wharf", "Compass Way", "Crane Lane", "Customs Road",
    ...
]

const TIDE_MARKS := [6,21,25,14,16,26,20,28,27,24,6,25,13,6,17,25]

static func road_for_terminal(number:int) -> String:
    var road_id:int = TIDE_MARKS[number-1] ^ ((3*number) & 31)
    return ROADS[road_id]
