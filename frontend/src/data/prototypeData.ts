export type Language = 'en' | 'ur';
export type DistrictId = 'dadu' | 'sukkur' | 'thatta';
export type RouteMode = 'route1' | 'route2' | 'route3';
export type PageId = 'overview' | 'early' | 'detection' | 'alerts' | 'reports' | 'routing' | 'relief' | 'funding';

export const copy = {
  en: {
    prototype: 'Prototype mode',
    demo: 'Prepared Pakistan flood response scenario',
    title: 'ResQFlood | Pakistan Flood Operations Dashboard',
    subtitle: 'Early warning, situation reports, relief routing, and resource coordination',
    monitoring: 'Monitoring coverage',
    activePilot: 'Active pilot districts',
    dataReady: 'Data ready',
    future: 'Future coverage',
    alerts: 'Forecasting and alerts',
    satellite: 'Latest Sentinel-1 SAR check',
    impact: 'Impact estimate',
    routing: 'Road access and routes',
    priority: 'Priority and relief demand',
    validation: 'Reliability snapshot',
    floodArea: 'Flood area',
    affectedPeople: 'Affected people',
    buildings: 'Exposed households',
    crops: 'Flooded cropland',
    roads: 'Roads at risk',
    settlements: 'Affected settlements',
    route1: 'Route 1',
    route2: 'Route 2',
    route3: 'Route 3',
    safe: 'Safe',
    open: 'Open',
    risky: 'Risky',
    blocked: 'Blocked',
    unreachable: 'Unreachable',
    confidence: 'Confidence',
    layerFlood: 'Flood extent',
    layerRoads: 'Road status',
    layerSettlements: 'Settlements',
    layerDepots: 'Relief centers',
    layerWater: 'Permanent water',
  },
  ur: {
    prototype: 'Prototype mode',
    demo: 'Pakistan flood response sample scenario',
    title: 'ResQFlood | Pakistan Flood Operations Dashboard',
    subtitle: 'Early warning, situation reports, relief routing, and resource coordination',
    monitoring: 'Monitoring coverage',
    activePilot: 'Active pilot districts',
    dataReady: 'Data ready',
    future: 'Future coverage',
    alerts: 'Forecasting and alerts',
    satellite: 'Latest Sentinel-1 SAR check',
    impact: 'Impact estimate',
    routing: 'Road access and routes',
    priority: 'Priority and relief demand',
    validation: 'Reliability snapshot',
    floodArea: 'Flood area',
    affectedPeople: 'Affected people',
    buildings: 'Exposed households',
    crops: 'Flooded cropland',
    roads: 'Roads at risk',
    settlements: 'Affected settlements',
    route1: 'Route 1',
    route2: 'Route 2',
    route3: 'Route 3',
    safe: 'Safe',
    open: 'Open',
    risky: 'Risky',
    blocked: 'Blocked',
    unreachable: 'Unreachable',
    confidence: 'Confidence',
    layerFlood: 'Flood extent',
    layerRoads: 'Road status',
    layerSettlements: 'Settlements',
    layerDepots: 'Relief centers',
    layerWater: 'Permanent water',
  },
};

export type Copy = typeof copy.en;
export type LayerKey = 'layerFlood' | 'layerRoads' | 'layerSettlements' | 'layerDepots' | 'layerWater';

export const navItems: { id: PageId; label: string }[] = [
  { id: 'overview', label: 'Situation Room' },
  { id: 'early', label: 'Early Assessment' },
  { id: 'detection', label: 'Flood Detection' },
  { id: 'alerts', label: 'Forecasts & Alerts' },
  { id: 'reports', label: 'Situation Reports' },
  { id: 'routing', label: 'Operations Routing' },
  { id: 'relief', label: 'Relief Allocation' },
  { id: 'funding', label: 'Risk Finance' },
];

export const districts = {
  dadu: {
    name: 'Dadu',
    province: 'Sindh',
    severity: 'Critical',
    signal: 92,
    floodArea: '418 km2',
    affectedPeople: '126,400',
    buildings: '18,760',
    crops: '43,200 ha',
    roads: '71 km',
    settlements: 26,
    updated: '06 Sep 2022, 01:18',
    confidence: 78,
    note: 'Pilot scenario with TU Wien reference coverage.',
  },
  sukkur: {
    name: 'Sukkur',
    province: 'Sindh',
    severity: 'High',
    signal: 76,
    floodArea: '184 km2',
    affectedPeople: '48,900',
    buildings: '6,420',
    crops: '16,800 ha',
    roads: '29 km',
    settlements: 14,
    updated: '06 Sep 2022, 01:18',
    confidence: 72,
    note: 'Data-ready district, routing shown with sample depots.',
  },
  thatta: {
    name: 'Thatta',
    province: 'Sindh',
    severity: 'Moderate',
    signal: 58,
    floodArea: '96 km2',
    affectedPeople: '31,700',
    buildings: '4,110',
    crops: '9,600 ha',
    roads: '18 km',
    settlements: 9,
    updated: '08 Sep 2022, 13:35',
    confidence: 66,
    note: 'Demo district for coastal/floodplain workflow.',
  },
};

export const routeData = {
  route1: {
    distance: '28.4 km',
    time: '52 min',
    risk: 'Risky',
    status: 'Use only after field verification',
    description: 'Direct corridor with two flood-exposed road segments and one bridge watch point.',
  },
  route2: {
    distance: '41.8 km',
    time: '1 hr 26 min',
    risk: 'Safe',
    status: 'Recommended for relief convoy',
    description: 'Longer corridor that avoids high-risk flood overlap and known bridge watch points.',
  },
  route3: {
    distance: '36.2 km',
    time: '1 hr 08 min',
    risk: 'Risky',
    status: 'Backup route with caution',
    description: 'Backup corridor with one low-confidence rural segment near a canal crossing.',
  },
};

export const reliefRows = [
  ['Johi cluster', 'Critical', '18,200', 'Risky', 'food 3,640 packs, tents 720'],
  ['Mehar south', 'Critical', '11,600', 'Unreachable', 'boat support, medicine, rescue'],
  ['Khairpur Nathan Shah', 'High', '9,800', 'Open', 'food 1,960 packs, water kits'],
  ['Sehwan rural belt', 'Medium', '5,400', 'Risky', 'mobile clinic, dry ration'],
];

export const reports = [
  {
    id: 'pak-2022-sindh',
    title: 'Situation Report - Pakistan Floods 2022 Sindh Pilot',
    date: '2022-09-06',
    year: '2022',
    district: 'Dadu, Sukkur, Thatta',
    severity: 'Critical',
    summary: 'Major flood extent detected across Sindh pilot districts with high population and crop exposure.',
    details: ['628 km2 estimated flood extent', '206,900 people potentially exposed', '94 km roads at risk', '69,600 ha cropland affected'],
  },
  {
    id: 'dadu-2022',
    title: 'Situation Report - Dadu District Flood Assessment',
    date: '2022-09-06',
    year: '2022',
    district: 'Dadu',
    severity: 'Critical',
    summary: 'Highest alert district in the prototype scenario with multiple risky access corridors.',
    details: ['26 affected settlements', '18,760 exposed households/buildings', '3 settlements marked unreachable', 'Route 2 recommended for relief convoy'],
  },
  {
    id: 'sukkur-2022',
    title: 'Operations Report - Sukkur Access and Relief',
    date: '2022-09-08',
    year: '2022',
    district: 'Sukkur',
    severity: 'High',
    summary: 'Moderate flood spread with available depot access and three route corridor options.',
    details: ['14 affected settlements', '29 km road risk', 'Primary depot remains reachable', 'Food and water kits prioritized'],
  },
];

export const alertNotifications = [
  ['Dadu', 'Critical', 'New water detected outside permanent-water mask', 'Process latest SAR scene'],
  ['Sukkur', 'High', 'Road corridor confidence dropped below 75%', 'Review route options'],
  ['Thatta', 'Moderate', 'Coastal floodplain watch remains active', 'Monitor next satellite pass'],
];

export const earlyRiskFactors = [
  ['Official warning', 'PMD/PDMA advisory active for Indus floodplain districts', 'High'],
  ['River and canal proximity', 'Roads and settlements within 500 m of major water channels', 'High'],
  ['Low-lying terrain', 'SRTM/Copernicus DEM flags flat areas likely to collect water', 'Medium'],
  ['Bridge watch points', 'Road-river crossings marked for manual verification', 'High'],
  ['Manual updates', 'Field team can mark road open, risky, blocked, or unknown', 'Active'],
];

export const earlyRoadRisks = [
  ['N-55 corridor near Johi', 'Risky', 'Low-lying floodplain and active warning'],
  ['Mehar canal crossing', 'Avoid', 'Bridge watch point with nearby river/canal risk'],
  ['Sukkur depot access road', 'Open', 'Outside high-risk DEM and river buffer'],
  ['Khairpur Nathan Shah link', 'Watch', 'Road crosses historical flood-prone zone'],
];

export const earlySettlementRisks = [
  ['Johi cluster', 'High', 'Near river buffer, low elevation, warning active'],
  ['Mehar south', 'High', 'Likely access disruption near canal crossings'],
  ['Sehwan rural belt', 'Medium', 'Floodplain watch, route verification needed'],
  ['Sukkur peri-urban', 'Low', 'Main depot access remains outside early-risk zone'],
];

export const pipelineSteps = [
  ['01', 'Ingest', 'Fetch SAR scene, reference masks, roads, settlements, crops, and population grids.'],
  ['02', 'Analyze', 'Run flood classification, remove permanent water, score confidence, and aggregate impact.'],
  ['03', 'Plan', 'Calculate routes, unreachable settlements, relief demand, camp suitability, and funding gap.'],
  ['04', 'Publish', 'Show map layers, advisories, situation reports, allocation tables, and finance summaries.'],
];

export const reliefCenters = [
  ['Sukkur Relief Depot', '18.4 km', 'Open', 'Food, tents, medicine'],
  ['Dadu District Store', '11.7 km', 'Risky', 'Food packs, water kits'],
  ['Sehwan Camp Hub', '31.2 km', 'Open', 'Shelter kits, mobile clinic'],
];

export const fundingItems = [
  ['Emergency food packs', 'Rs. 18.2M', '3,640 packs for high-priority settlements'],
  ['Temporary shelters', 'Rs. 24.5M', '720 tents and basic camp equipment'],
  ['Medical and rescue support', 'Rs. 9.8M', 'Medicine kits, boat access, mobile health support'],
  ['Transport fuel and convoy cost', 'Rs. 6.4M', 'Trips from relief depots using safe route corridors'],
];

export const layerList: LayerKey[] = [
  'layerFlood',
  'layerRoads',
  'layerSettlements',
  'layerDepots',
  'layerWater',
];
