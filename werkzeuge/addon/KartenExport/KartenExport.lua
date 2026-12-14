-- Einmal-Export aller Kartendaten: /kartenexport, danach /reload.
local MAX_MAP, MAX_AREA = 5000, 20000

-- Aufruf, der bei fehlender Funktion oder Fehler einfach nichts liefert
local function try(fn, ...)
    if not fn then return end
    local ok, a, b, c, d = pcall(fn, ...)
    if ok then return a, b, c, d end
end

local function xy(v)
    if v then
        local x, y = v:GetXY()
        return { x, y }
    end
end

-- Weltkoordinaten eines Punktes der Karte (0..1); liefert Weltkarten-ID und {x, y}
local function world(mapID, x, y)
    local continent, pos = try(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x, y))
    return continent, xy(pos)
end

local function rect(mapID, parentID)
    local l, r, t, b = try(C_Map.GetMapRectOnMap, mapID, parentID)
    if l then return { l, r, t, b } end
end

-- Kontinent: in der Elternkette nach oben gehen
local function continentOf(info)
    local guard = 0
    while info and guard < 20 do
        if info.mapType == Enum.UIMapType.Continent then return info.mapID end
        info = try(C_Map.GetMapInfo, info.parentMapID)
        guard = guard + 1
    end
end

local function points(list)
    local out = {}
    for _, p in ipairs(list or {}) do
        out[#out + 1] = {
            id = p.areaPoiID or p.nodeID,
            name = p.name,
            desc = p.description,
            faction = p.faction,
            pos = xy(p.position),
        }
    end
    if #out > 0 then return out end
end

local function areaPois(mapID)
    local out = {}
    for _, id in ipairs(try(C_AreaPoiInfo and C_AreaPoiInfo.GetAreaPOIForMap, mapID) or {}) do
        out[#out + 1] = try(C_AreaPoiInfo.GetAreaPOIInfo, mapID, id)
    end
    return points(out)
end

local function export()
    local version, build, date, toc = GetBuildInfo()
    local db = {
        version = version, build = build, date = date, toc = toc,
        locale = GetLocale(),
        maps = {}, areas = {},
    }
    local maps, areas = 0, 0

    for id = 1, MAX_MAP do
        local info = try(C_Map.GetMapInfo, id)
        if info then
            local m = {
                name = info.name,
                type = info.mapType,
                parent = info.parentMapID,
                continent = continentOf(info),
            }
            m.world, m.topLeft = world(id, 0, 0)
            local _, bottomRight = world(id, 1, 1)
            m.bottomRight = bottomRight
            if info.parentMapID and info.parentMapID > 0 then
                m.onParent = rect(id, info.parentMapID)
            end
            if m.continent and m.continent ~= id then
                m.onContinent = rect(id, m.continent)
            end
            m.pois = areaPois(id)
            m.taxi = points(try(C_TaxiMap and C_TaxiMap.GetTaxiNodesForMap, id))
            db.maps[id] = m
            maps = maps + 1
        end
    end

    -- Namen aller Gebiete (Orte unterhalb der Zonen), ohne Position
    for id = 1, MAX_AREA do
        local name = try(C_Map.GetAreaInfo, id)
        if name and name ~= "" then
            db.areas[id] = name
            areas = areas + 1
        end
    end

    KartenExportDB = db
    print(("KartenExport: %d Karten, %d Gebiete gespeichert. Jetzt /reload."):format(maps, areas))
end

SLASH_KARTENEXPORT1 = "/kartenexport"
SlashCmdList.KARTENEXPORT = export
