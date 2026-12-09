-- WoWMapMessung.lua: misst beim normalen Spielen die genaue Lage von Kartenpunkten für die WoW-Map.
--   geistheiler  Gespräch mit einem Geistheiler (NPC 6491, nur als Geist möglich)
--   friedhof     Ankunft als Geist am Friedhof nach dem Freilassen
--   gastwirt     Gespräch mit einem Gastwirt (Gesprächsoption „Gasthaus zum Zuhause machen“)
--   flugmeister  geöffnete Flugkarte, dazu der eigene Flugpunkt (TaxiNodes-ID)
--   instanz      Betreten einer Instanz: letzte Außenposition vor dem Ladebildschirm, Name und MapID aus GetInstanceInfo
-- Gemessen wird die Position des eigenen Charakters wie in Magic Paths (Spiel/Position.lua): karte = UiMap,
-- x/y = 0–1; dazu Weltkoordinaten (kontinent, wx, wy) als Rückfall. Gespeichert wird in WoWMapMessungDB.messungen;
-- das Spiel schreibt die Datei beim Ausloggen oder bei /reload. Auswertung: werkzeuge/pruefe_lage.py.
--
-- Spiel-APIs geprüft gegen die Blizzard-Quelle für Forever 1.60.1 (71346): github.com/Gethe/wow-ui-source,
-- Zweig forever, Blizzard_APIDocumentationGenerated (Map, GossipInfo, PlayerInteractionManager, TaxiMap,
-- DeathInfo, LoadingScreen, System, Instance, Unit, Build, SystemTime, UITimer). GetTaxiMapID, CreateVector2D,
-- issecretvalue, GetSubZoneText und GetZoneText laufen so in Magic Paths bzw. NaowhForever.
-- Symbol-IDs der Gesprächsoptionen aus dem Forever-Client (Dateinamen-Hash im CASC-Root).
local addonName = ...

local DB_VERSION = 1
local GEISTHEILER_NPC = 6491
local SYMBOL_GASTWIRT = {       -- Option „Gasthaus zum Zuhause machen“ (beide IDs prüft auch RXPGuides)
    [132052] = true,           -- Interface\GossipFrame\BinderGossipIcon.blp
    [136458] = true,           -- Interface\Minimap\Tracking\Innkeeper.blp
}
local SYMBOL_HEILER = { [132054] = true } -- Interface\GossipFrame\HealerGossipIcon.blp
local TAKT = 0.2               -- Sekunden zwischen zwei Positionsproben
local GLEICH = 0.0015          -- so nah (Anteil der Kartenbreite) gilt eine Messung als dieselbe Stelle
local SPERRE = 10              -- Sekunden: ein Gespräch zählt einmal, auch wenn mehrere Ereignisse kommen
local HOECHSTENS = 2000        -- mehr Messungen werden nicht aufbewahrt (die ältesten fallen weg)
local GEIST_WARTEN = 20        -- Sekunden nach dem Freilassen, in denen die Ankunft am Friedhof gemessen wird
local GEIST_PRUEFEN = 2        -- Sekunden: ist der Charakter dann kein Geist, wurde er wiederbelebt
local LADEN_ALTER = 2          -- Sekunden: so alt darf die letzte Außenposition beim Ladebildschirm sein
local LADEN_WARTEN = 120       -- Sekunden: so lange darf ein Ladebildschirm dauern
local BESCHWOERUNG = 180       -- Sekunden nach einer Beschwörungsanfrage gilt ein Instanzwechsel als Teleport

local ART_TEXT = {
    geistheiler = "Geistheiler", friedhof = "Friedhof (Ankunft als Geist)", gastwirt = "Gastwirt",
    flugmeister = "Flugmeister", instanz = "Instanz-Eingang",
}
local ART_REIHE = { "geistheiler", "friedhof", "gastwirt", "flugmeister", "instanz" }

local db, build, fehlerGemeldet
local fehlend = {}  -- Ereignisse, die das Spiel nicht kennt
local zuletzt       -- letzte Außenposition (Probe alle TAKT Sekunden)
local vorLaden      -- Außenposition beim Beginn eines Ladebildschirms
local tod           -- Lage der Leiche, solange der Charakter tot und noch kein Geist ist
local geistSeit     -- GetTime() bei PLAYER_ALIVE, bis die Ankunft am Friedhof gemessen ist
local beschwoerung  -- GetTime() der letzten Beschwörungsanfrage
local gesperrt = {}

local function chat(text)
    DEFAULT_CHAT_FRAME:AddMessage("|cff66ccffWoW Map Messung:|r " .. text)
end

local function sage(text)
    if not (db and db.stumm) then chat(text) end
end

-- Zahl mit deutschem Komma, z. B. 60,9.
local function zahl(v, stellen)
    return (string.format("%." .. (stellen or 1) .. "f", v):gsub("%.", ","))
end

-- Führt f geschützt aus: ein Fehler stört das Spiel nicht, wird einmal im Chat gemeldet und gespeichert.
local function sicher(f, ...)
    local ok, fehler = pcall(f, ...)
    if ok then return end
    fehler = tostring(fehler)
    if db then db.fehler = { text = fehler, zeit = GetServerTime and GetServerTime() or time(), build = build } end
    if not fehlerGemeldet then
        fehlerGemeldet = true
        chat("|cffff6060Fehler:|r " .. fehler)
    end
end

-- Forever liefert manche Werte je nach Lage als Geheimwert; die sind hier nicht verwendbar.
local function lesbar(v)
    if v ~= nil and issecretvalue and issecretvalue(v) then return nil end
    return v
end

local function draussen()
    return not IsInInstance()
end

-- Position des Charakters wie in Magic Paths: karte = UiMap, x/y 0–1, oder nil (z. B. in Instanzen).
local function position()
    if not (C_Map and C_Map.GetBestMapForUnit and C_Map.GetPlayerMapPosition) then return nil end
    local karte = lesbar(C_Map.GetBestMapForUnit("player"))
    if not karte then return nil end
    local pos = C_Map.GetPlayerMapPosition(karte, "player")
    if not pos then return nil end
    local x, y = pos:GetXY()
    x, y = lesbar(x), lesbar(y)
    if not x or not y or (x == 0 and y == 0) then return nil end
    return { karte = karte, x = x, y = y }
end

-- Weltkoordinaten zur Kartenposition: Rückfall für pruefe_lage.py, falls es die Karte nicht kennt.
local function mitWelt(p)
    if p and not p.wx and C_Map.GetWorldPosFromMapPos and CreateVector2D then
        local kontinent, welt = C_Map.GetWorldPosFromMapPos(p.karte, CreateVector2D(p.x, p.y))
        if kontinent and welt then p.kontinent, p.wx, p.wy = kontinent, welt.x, welt.y end
    end
    return p
end

local function gebiet()
    local t = lesbar(GetSubZoneText and GetSubZoneText())
    if not t or t == "" then t = lesbar(GetZoneText and GetZoneText()) end
    if t == "" then return nil end
    return t
end

local function kartenname(karte)
    local info = C_Map.GetMapInfo and C_Map.GetMapInfo(karte)
    return info and info.name or ("Karte " .. tostring(karte))
end

-- NPC-ID und Name des Gegenübers; die ID steht in der GUID: Creature-0-<Server>-<Instanz>-<Zone>-<NPC-ID>-<Nummer>.
local function gegenueber()
    local guid = lesbar(UnitGUID("npc"))
    local id
    if type(guid) == "string" then
        local typ, nr = guid:match("^(%a+)%-[^-]*%-[^-]*%-[^-]*%-[^-]*%-(%d+)")
        if typ == "Creature" then id = tonumber(nr) end
    end
    return id, lesbar(UnitName("npc"))
end

local function gleicheStelle(m, art, p, felder)
    return m.art == art and m.karte == p.karte and m.npc == felder.npc and m.knoten == felder.knoten
        and m.instanz == felder.instanz and math.abs(m.x - p.x) < GLEICH and math.abs(m.y - p.y) < GLEICH
end

-- Speichert eine Messung. Dieselbe Stelle noch einmal gemessen: Lage mitteln und „anzahl“ hochzählen.
local function speichern(art, p, felder)
    if not (db and p) then return end
    local sperre = art .. ":" .. tostring(felder.npc or felder.knoten or felder.instanz or "")
    local jetzt = GetTime()
    if gesperrt[sperre] and jetzt - gesperrt[sperre] < SPERRE then return end
    gesperrt[sperre] = jetzt
    mitWelt(p)
    local zeit = GetServerTime and GetServerTime() or time()
    local wer = felder.name or felder.knotenname
    for _, m in ipairs(db.messungen) do
        if gleicheStelle(m, art, p, felder) then
            local n = m.anzahl or 1
            m.x, m.y = (m.x * n + p.x) / (n + 1), (m.y * n + p.y) / (n + 1)
            if m.wx and p.wx and m.kontinent == p.kontinent then
                m.wx, m.wy = (m.wx * n + p.wx) / (n + 1), (m.wy * n + p.wy) / (n + 1)
            end
            m.anzahl, m.zeit, m.build = n + 1, zeit, build
            sage(string.format("%s erneut gemessen: %s (%d×)", ART_TEXT[art], wer or m.gebiet or "?", n + 1))
            return
        end
    end
    local m = { art = art, karte = p.karte, x = p.x, y = p.y, kontinent = p.kontinent, wx = p.wx, wy = p.wy,
        gebiet = p.gebiet or gebiet(), zeit = zeit, build = build, anzahl = 1 }
    for k, v in pairs(felder) do m[k] = v end
    db.messungen[#db.messungen + 1] = m
    while #db.messungen > HOECHSTENS do table.remove(db.messungen, 1) end
    sage(string.format("%s gemessen: %s (%s %s / %s)", ART_TEXT[art], wer or m.gebiet or "?",
        kartenname(p.karte), zahl(p.x * 100), zahl(p.y * 100)))
end

local function hatSymbol(symbole)
    if not (C_GossipInfo and C_GossipInfo.GetOptions) then return false end
    for _, o in ipairs(C_GossipInfo.GetOptions() or {}) do
        local icon, ersatz = lesbar(o.icon), lesbar(o.overrideIconID)
        if (icon and symbole[icon]) or (ersatz and symbole[ersatz]) then return true end
    end
    return false
end

local function interaktion(typ, name)
    local t = Enum and Enum.PlayerInteractionType
    return typ ~= nil and t ~= nil and t[name] ~= nil and typ == t[name]
end

-- Gespräch mit einem NPC: Geistheiler oder Gastwirt? (typ nur bei PLAYER_INTERACTION_MANAGER_FRAME_SHOW)
local function beiGespraech(ereignis, typ)
    if not draussen() then return end
    local id, name = gegenueber()
    if id == GEISTHEILER_NPC or ereignis == "CONFIRM_XP_LOSS" or interaktion(typ, "SpiritHealer")
        or (ereignis == "GOSSIP_SHOW" and UnitIsDeadOrGhost("player") and hatSymbol(SYMBOL_HEILER)) then
        speichern("geistheiler", position(), { npc = id, name = name })
    elseif ereignis == "CONFIRM_BINDER" or interaktion(typ, "Binder")
        or (ereignis == "GOSSIP_SHOW" and hatSymbol(SYMBOL_GASTWIRT)) then
        speichern("gastwirt", position(), { npc = id, name = name })
    end
end

-- Flugkarte geöffnet: Position beim Flugmeister und der eigene Flugpunkt (Zustand „Current“).
local function beiFlugkarte()
    if not draussen() then return end
    local id, name = gegenueber()
    local knoten, knotenname
    if GetTaxiMapID and C_TaxiMap and C_TaxiMap.GetAllTaxiNodes and Enum and Enum.FlightPathState then
        local karte = GetTaxiMapID()
        local liste = karte and C_TaxiMap.GetAllTaxiNodes(karte)
        if type(liste) == "table" then
            for _, k in ipairs(liste) do
                if k.state == Enum.FlightPathState.Current then
                    knoten, knotenname = k.nodeID, k.name
                    break
                end
            end
        end
    end
    speichern("flugmeister", position(), { npc = id, name = name, knoten = knoten, knotenname = knotenname })
end

local function beiTod()
    tod = position()
    geistSeit = nil
end

-- PLAYER_ALIVE kommt beim Freilassen (dann ist der Charakter ein Geist und wird zum Friedhof versetzt)
-- und beim Wiederbeleben vor dem Freilassen (dann nicht).
local function beiLeben()
    geistSeit = GetTime()
end

local function geistPruefen()
    if not geistSeit then return end
    local dauer = GetTime() - geistSeit
    if dauer > GEIST_WARTEN then
        geistSeit = nil
        return
    end
    if not UnitIsGhost("player") then
        if dauer > GEIST_PRUEFEN then geistSeit = nil end
        return
    end
    if not draussen() then return end
    local p = position()
    if not p then return end
    -- Solange die Position noch die der Leiche ist, hat das Spiel den Geist noch nicht versetzt.
    if tod and p.karte == tod.karte and math.abs(p.x - tod.x) < GLEICH and math.abs(p.y - tod.y) < GLEICH then return end
    geistSeit = nil
    speichern("friedhof", p, {})
end

-- Letzte Außenposition für Instanz-Eingänge.
local function probe()
    if not draussen() then
        zuletzt = nil
        return
    end
    local p = position()
    if not p then return end
    p.t = GetTime()
    p.tempo = lesbar(GetUnitSpeed("player"))
    zuletzt = p
end

-- PLAYER_LEAVING_WORLD / LOADING_SCREEN_ENABLED: Außenposition festhalten, bevor die Welt wechselt.
local function beiLadebeginn()
    local jetzt = GetTime()
    if vorLaden and jetzt - vorLaden.start < 5 then return end -- beide Ereignisse kommen kurz nacheinander
    vorLaden = nil
    if not draussen() then return end
    local frisch = zuletzt and jetzt - zuletzt.t <= LADEN_ALTER
    local p = position()
    if p then
        p.alter = 0
        p.tempo = lesbar(GetUnitSpeed("player"))
        if (not p.tempo or p.tempo == 0) and frisch then p.tempo = zuletzt.tempo end
    elseif frisch then
        p = zuletzt
        p.alter = jetzt - zuletzt.t
    else
        return
    end
    p.start = jetzt
    p.gebiet = gebiet()
    p.beschworen = (beschwoerung and jetzt - beschwoerung < BESCHWOERUNG) or nil
    vorLaden = mitWelt(p)
end

-- PLAYER_ENTERING_WORLD: in einer Gruppen- oder Schlachtzugsinstanz angekommen → Eingang speichern.
-- Ohne Bewegung beim Wechsel oder nach einer Beschwörungsanfrage gilt der Wechsel als Teleport.
local function beiWeltEintritt(ersterStart, neuGeladen)
    local p = vorLaden
    vorLaden = nil
    if ersterStart or neuGeladen or not p or GetTime() - p.start > LADEN_WARTEN then return end
    C_Timer.After(1, function()
        sicher(function()
            local drin, typ = IsInInstance()
            if not drin or (typ ~= "party" and typ ~= "raid") then return end
            local name, _, _, _, spieler, _, _, karteId = GetInstanceInfo()
            local teleport = p.beschworen or (p.tempo ~= nil and p.tempo == 0) or nil
            speichern("instanz", p, { instanz = karteId, name = name, typ = typ, spieler = spieler,
                tempo = p.tempo, alter = p.alter, teleport = teleport })
        end)
    end)
end

local function takt()
    if UnitIsDeadOrGhost("player") and not UnitIsGhost("player") then tod = position() or tod end
    probe()
    geistPruefen()
end

local function vorbereiten()
    WoWMapMessungDB = WoWMapMessungDB or {}
    db = WoWMapMessungDB
    db.version = DB_VERSION
    db.messungen = db.messungen or {}
    local version, nummer = GetBuildInfo()
    if version and nummer then build = version .. "." .. nummer end
    if #fehlend > 0 then chat("Diese Ereignisse kennt das Spiel nicht: " .. table.concat(fehlend, ", ")) end
end

local function zeigeStand()
    local je, teile = {}, {}
    for _, m in ipairs(db.messungen) do je[m.art] = (je[m.art] or 0) + 1 end
    for _, art in ipairs(ART_REIHE) do
        if je[art] then teile[#teile + 1] = ART_TEXT[art] .. " " .. je[art] end
    end
    chat(#db.messungen .. " Messungen" .. (#teile > 0 and (": " .. table.concat(teile, ", ")) or "") .. ".")
    local m = db.messungen[#db.messungen]
    if m then
        chat(string.format("Zuletzt: %s %s (%s %s / %s)", ART_TEXT[m.art] or m.art, m.name or m.knotenname or m.gebiet or "",
            kartenname(m.karte), zahl(m.x * 100), zahl(m.y * 100)))
    end
    if db.fehler then chat("Letzter Fehler: " .. db.fehler.text) end
    chat("Gespeichert wird beim Ausloggen oder mit /reload. /wmm hier zeigt die eigene Position, /wmm stumm schaltet die Meldungen um.")
end

local BEI = {
    ADDON_LOADED = function(name) if name == addonName then vorbereiten() end end,
    GOSSIP_SHOW = function() beiGespraech("GOSSIP_SHOW") end,
    PLAYER_INTERACTION_MANAGER_FRAME_SHOW = function(typ) beiGespraech("PLAYER_INTERACTION_MANAGER_FRAME_SHOW", typ) end,
    CONFIRM_XP_LOSS = function() beiGespraech("CONFIRM_XP_LOSS") end,
    CONFIRM_BINDER = function() beiGespraech("CONFIRM_BINDER") end,
    TAXIMAP_OPENED = beiFlugkarte,
    PLAYER_DEAD = beiTod,
    PLAYER_ALIVE = beiLeben,
    CONFIRM_SUMMON = function() beschwoerung = GetTime() end,
    PLAYER_LEAVING_WORLD = beiLadebeginn,
    LOADING_SCREEN_ENABLED = beiLadebeginn,
    PLAYER_ENTERING_WORLD = beiWeltEintritt,
}

local rahmen = CreateFrame("Frame")
for ereignis in pairs(BEI) do
    if not pcall(rahmen.RegisterEvent, rahmen, ereignis) then fehlend[#fehlend + 1] = ereignis end
end
rahmen:SetScript("OnEvent", function(_, ereignis, ...)
    if ereignis ~= "ADDON_LOADED" and not db then return end
    sicher(BEI[ereignis], ...)
end)

local seit = 0
rahmen:SetScript("OnUpdate", function(_, vergangen)
    seit = seit + vergangen
    if seit < TAKT or not db then return end
    seit = 0
    sicher(takt)
end)

SLASH_WOWMAPMESSUNG1 = "/wmm"
SLASH_WOWMAPMESSUNG2 = "/wowmapmessung"
SlashCmdList["WOWMAPMESSUNG"] = function(eingabe)
    sicher(function()
        if not db then return end
        local wort = (eingabe or ""):lower():match("^%s*(%S*)")
        if wort == "stumm" then
            db.stumm = not db.stumm or nil
            chat(db.stumm and "Meldungen aus." or "Meldungen an.")
        elseif wort == "hier" then
            local p = mitWelt(position())
            if not p then
                chat("Hier liefert das Spiel keine Kartenposition (z. B. in Instanzen).")
                return
            end
            chat(string.format("%s (Karte %d) %s / %s, %s", kartenname(p.karte), p.karte, zahl(p.x * 100, 2),
                zahl(p.y * 100, 2), gebiet() or ""))
        else
            zeigeStand()
        end
    end)
end
