"""Fishing and hunting: rules per country and well-known waters, in our own words. Checked 25 December 2026."""
G='https://www.fishingworldguide.com/en/blog/'
RULES={ # cc: {f: [[lines], [[source, url], ...]], g: ...}
'za':dict(
 f=[['Sea and tidal rivers: you need a national recreational fishing permit, sold online by the fisheries department. The March 2025 tariff was R76, or R50 for the cheaper option.',
     'Dams and rivers: each province has its own freshwater licence. In the Western Cape, CapeNature sells one that is valid for 12 months.',
     'Shad (elf) may not be caught from 1 October to 30 November.',
     'Some marine reserves are closed. De Hoop allows no fishing at all. In Tsitsikamma only registered local anglers may fish, in marked zones. Betty\'s Bay, Table Mountain and iSimangaliso have open and closed zones.',
     'Many dams are in a reserve or resort, so expect a gate fee too.'],
    [['Government Gazette 52199',''],['Western Cape Government','https://www.westerncape.gov.za/fishing-western-cape']]],
 g=[['You need the landowner\'s written permission in every province, and usually a hunting licence or permit from that province as well.',
     'Seasons and species differ by province, and by whether the farm has an exemption. Ask the farm for its exemption or permit before you pay.',
     'In the Western Cape, protected game needs a licence in season and a permit outside it.',
     'Most hunting is on private game farms, which are not on the public map. Hunting associations can help you to find a registered outfitter.'],
    [['CapeNature hunting guide',''],["Farmer's Weekly",''],['Professional Hunters\' Association of South Africa','https://phasa.co.za/']]]),
'na':dict(
 f=[['Every angler needs a permit, and the sea and inland waters have separate ones. The sea permit costs N$50 a day or N$1 500 a month. Older guides still show N$14 a month.',
     'At sea you may keep 10 fish a day.',
     'Shore fishing is allowed only at Terrace Bay and Torra Bay, from the Ugab River to Walvis Bay except Cape Cross, from Pelican Point to Sandwich Harbour, around Lüderitz, and in the far south.',
     'One 2026 guide says the coast from Paaltjies to Sandwich Harbour closes from January to March, when fish spawn. Ask before you drive there.'],
    [['Namibian Sun','https://namibiansun.com/news/daily-fishing-permits-available'],['Travel News Namibia','https://travelnewsnamibia.com/?p=41256'],['Fishing World Guide, April 2026',G+'fishing-in-namibia']]],
 g=[['Trophy hunting is open from 1 February to 30 November, only on registered land and with a registered Namibian guide or professional hunter.',
     'General game: the 2026 season was announced on 30 April, and some of it ran until the end of August. Guinea fowl was open from 1 June to 30 September, 10 birds a day. The 2027 dates are not out yet.'],
    [['Namibia Professional Hunting Association','https://www.napha-namibia.com/'],['Observer24, 2026','https://observer24.com.na/?p=52040']]],gs=[12,1]),
'bw':dict(
 f=[['Open season is 1 March to 31 December. All fishing is closed in January and February.',
     'A licence costs citizens BWP30 a month or BWP360 a year. Others pay BWP300 or BWP600. Get it at a wildlife department office. You must be 18 or older.',
     'Dams also need a permit from the Water Utilities Corporation.'],
    [['Government of Botswana','https://www.gov.bw/tourism/recreational-fishing-licence?page=0'],['Daily News, March 2026','https://dailynews.gov.bw/news-detail/90320']]],
 g=[['Hunting is run on quotas, in set concessions, through communities and licensed safari companies. You cannot arrive and hunt on your own.',
     'The season was April to September until 2023 and grew to nine months in 2024. Ask the operator for the current dates.',
     'Citizens and visitors of 18 and older can apply for a bird licence.'],
    [['Government of Botswana','https://www.gov.bw/tourism/bird-licence'],['Down To Earth, December 2025','https://www.downtoearth.org.in/africa/worry-over-sharp-rise-in-botswanas-wildlife-hunting-quotas-plans-for-year-round-elephant-hunting']]],fs=[1,2]),
'ls':dict(
 f=[['There is no national licence. The lodge or community that looks after the water sells you a permit, about M50 to M240 a day.',
     'At Semonkong only fly fishing is allowed and every fish goes back. Trout is closed there from 1 May to 31 August.',
     'Katse Dam has its own fishing rules under the Lesotho Highlands Development Authority. Get a permit before you cast.'],
    [['Fishing World Guide, June 2026',G+'fishing-in-lesotho'],['Semonkong Lodge','https://semonkonglodge.com/?p=1487'],['GroundUp, April 2025','https://www.ewn.co.za/2025/04/22/fight-over-fish-in-lesotho-s-katse-dam']]],
 g=[['We found no public hunting areas in Lesotho and no clear, current rules for visitors. Do not hunt unless the environment ministry has given you a permit in writing.'],[]]),
'sz':dict(
 f=[['The owner of the water decides: a private estate, a reserve or a fishing club. One 2026 guide puts permits at about US$3 to US$6, plus the reserve entry fee.',
     'The law has closed seasons for some fish. Ask the owner what is open.'],
    [['Fishing World Guide, June 2026',G+'fishing-in-eswatini'],['Freshwater fish law','https://www.ecolex.org/details/legislation/protection-of-freshwater-fish-act-1937-lex-faoc019268/']]],
 g=[['All hunting needs a permit from Big Game Parks, which runs the Game Act for the King\'s Office. That covers common game too.'],
    [['Big Game Parks','https://biggameparks.org/conservation']]]),
'mz':dict(
 f=[['You need a licence for all fishing: shore, boat and fresh water. Visitors can buy one for a day, a week or a month. A 2026 guide quotes US$20 to US$50, and many lodges arrange it.',
     'Fishing is banned within 100 m of estuaries, coral reefs and mangroves.',
     'In the marine reserve at Ponta do Ouro, bottom fishing and vertical jigging are not allowed.'],
    [['Fishing World Guide, April 2026',G+'fishing-in-mozambique'],['Decree 82/2021','https://leap.unep.org/en/countries/mz/national-legislation/decree-no-822021-approving-regulation-recreational-and-sport'],['Angler Publications, January 2026','https://www.anglerpublications.co.za/?p=6294']]],
 g=[['The 2026 season ran from 1 April to 30 November. We found no 2027 dates yet.',
     'Hunting happens in state concessions, called coutadas, and on game ranches, always through a licensed operator and with your own licence.'],
    [['Ministerial Order 45/2026','https://leap.unep.org/en/countries/mz/national-legislation/ministerial-order-no-452026-approving-hunting-quotas-2026-hunting'],['ANAC, the conservation agency','https://www.anac.gov.mz/en/turismo/turismo-cinegetico/']]],gs=[12,1,2,3]),
'zw':dict(
 f=[['Almost all waters need a ZimParks permit. An April 2026 guide quotes US$10 to US$20 a rod a day for visitors.',
     'Buy it at a ZimParks office, such as Kariba, Victoria Falls, Nyanga or Harare. It is not sold online. On private dams, ask the owner.',
     'Crocodiles and hippos live in the big lakes and the Zambezi. Stay out of the water and well back from the edge.'],
    [['Fishing World Guide, April 2026',G+'fishing-in-zimbabwe']]],
 g=[['Visitors hunt with a registered operator and a professional hunter licensed in Zimbabwe. Every hunter needs a permit form called a TR2, stamped by ZimParks.',
     'Hunting takes place in state safari areas, on communal land and on private land. Guides disagree about the season, so ask the operator.',
     'Lion, elephant and buffalo live in the safari areas. They are not places to walk or camp on your own.'],
    [['BookYourHunt','https://blog.bookyourhunt.com/hunting-in-zimbabwe-legal-aspects-tourism-attractions-and-professional-associations'],['Game Hunting Safaris','https://gamehuntingsafaris.com/hunting-in-zimbabwe-laws-and-licenses']]]),
'nz':dict(
 f=[['Trout and salmon: everyone needs a Fish & Game licence, whatever their age. The licence year runs from 1 October 2026 to 30 September 2027. Overseas visitors must buy a non-resident licence.',
     'Lake Taupō and Lake Rotoaira need a separate licence from the Department of Conservation, from 1 July to 30 June. An adult pays NZ$23 for 24 hours.',
     'Each region sets its own open waters, seasons and limits. A licence gives you no right to cross private land.',
     'Fish & Game keeps a map of more than 3 000 access points for anglers. We do not have permission to copy it, so use their map as well.'],
    [['Fish & Game New Zealand','https://fishandgame.org.nz/licences/fishing-licence-info/fishing-regulations/'],['Taupō licences','https://www.doc.govt.nz/FishingLicence'],['Map of access points','https://www.herengaanuku.govt.nz/knowledge/rivers-lakes-and-coast/access-along-rivers-lakes-and-the-coast/']]],
 g=[['You need a permit for public land. For open areas it is free, lasts 12 months and you get it online. Restricted areas and ballot blocks need their own permit.',
     'You need a New Zealand firearms licence, or a licence holder who supervises you closely at all times.',
     'Game birds: you need a Fish & Game licence and also a permit for the area.',
     'Walkers use the same land. Identify your target beyond all doubt.'],
    [['Department of Conservation, open permit','https://www.doc.govt.nz/parks-and-recreation/things-to-do/hunting/permits-and-licences/open-hunting-permit/'],['When you need a permit','https://www.doc.govt.nz/parks-and-recreation/things-to-do/hunting/permits-and-licences/hunting-permit/']]]),
}
R1=['Fishing Reminder','https://www.fishingreminder.com/fishing-times/africa/south-africa/free-state'];R2=['FishingBooker','https://fishingbooker.com/blog/the-best-fishing-spots-in-south-africa-top-8']
R3=['Travel News Namibia','https://travelnewsnamibia.com/?p=41256'];R4=['Gondwana Collection','https://gondwana-collection.com/blog/angling-in-namibia'];R5=['Fishing World Guide',G+'fishing-in-lesotho'];R6=['Fishing World Guide','https://www.fishingworldguide.com/en/eswatini']
R7=['Motebong Lodge','https://motebong.com/news/licensed-fishing'];R8=['Mozambique High Commission','https://mozambiquehighcommission.org.uk/fishing-in-mozambique.html'];R9=['Sportquest Holidays','https://www.sportquestholidays.com/destinations/mozambique-fishing/']
NK=['Kob','Galjoen','Blacktail','West Coast steenbras']
# country, name, regex of the mapped feature, sort of feature, water?, fish, text, source
SHUT={'Maletsunyane River, Semonkong':[5,6,7,8]}
WATERS=[
('south-africa','Vaal Dam',r'vaal ?dam','near:-26.89,28.12',1,['Carp','Catfish','Yellowfish'],'One of the busiest inland fisheries in the country. Summer is best for fish near the surface.',R1),
('south-africa','Gariep Dam',r'gariep dam','water',1,['Yellowfish','Carp','Catfish'],'Known for big yellowfish. From the shore, try the resort at Gariep Dam town and the Oviston side.',R1),
('south-africa','Bloemhof Dam',r'bloemhof dam','water',1,[],'Named as one of the main angling waters of the Free State and North West.',['Fishing Reminder','https://www.fishingreminder.com/fishing-spots/za/north-west']),
('south-africa','Hartbeespoort Dam',r'hartbeespoort dam','water',1,['Bass','Carp','Yellowfish','Catfish'],'A busy weekend water. Fish the rocky points and drowned trees.',['Fishing Reminder','https://www.fishingreminder.com/fishing-spots/za/north-west']),
('south-africa','Vaalkop Dam',r'vaalkop dam','water',1,[],'Named as one of the main angling waters of the North West.',['Fishing Reminder','https://www.fishingreminder.com/fishing-spots/za/north-west']),
('south-africa','Sterkfontein Dam',r'sterkfontein dam nature reserve','leisure',1,['Yellowfish'],'Clear mountain water and one of the best places in the country for yellowfish on fly. Catch and release.',['South African Tourism','https://southafrica.net/uk/en/travel/article/fly-fishing-wildlife-and-windsurfing-sterkfontein-dam-nature-reserve']),
('south-africa','Loskop Dam',r'loskop dam','water',1,['Bass'],'A large bass dam inside a nature reserve.',['Anglinks','https://www.anglinks.co.za/?p=39924']),
('south-africa','Albert Falls Dam',r'albert falls dam','water',1,['Bass'],'One of the top bass dams, close to Pietermaritzburg.',['EcoFlow guide','https://www.ecoflow.com/za/blog/best-fishing-spots-in-south-africa']),
('south-africa','Dullstroom',r'dullstroom','place',0,['Rainbow trout','Brown trout'],'The best-known trout town in South Africa. The dams and streams around it belong to lodges and clubs, so book first.',R2),
('south-africa','Rhodes',r'rhodes','near:-30.795,27.965',0,['Trout'],'A remote village with mountain streams. Fly fishing only.',R2),
('south-africa','Jonkershoek Valley',r'jonkershoek dam','water',0,['Rainbow trout'],'Dams in the valley are stocked with rainbow trout. Book before you go.',R2),
*[('namibia',n,rx,'place',0,NK,t,s) for n,rx,t,s in [
 ('Mile 8',r'(mile|myl) ?8( .*)?','Beach north of Swakopmund.',R3),('Mile 14',r'(mile|myl) ?14( .*)?','Beach and camp north of Swakopmund.',R3),('Mile 72',r'(mile|myl) ?72( .*)?','Angling camp north of Henties Bay.',R4),('Mile 108',r'(mile|myl) ?108( .*)?','The northern angling camp, far from shops and fuel.',R4),
 ('Wlotzkasbaken',r'wlot[sz]kas ?baken','Beach fishing beside the small holiday settlement.',R4),('Jakkalsputz',r'jakkals?puts?z?','Angling beach and camp just south of Henties Bay.',R3),('Die Drom',r'die drom.*','Well-known hole just north of Wlotzkasbaken.',R3),('Bennie se Rooi Lorrie',r'bennie se.*','Well-known hole between Swakopmund and Henties Bay.',R3),('Sarah se Gat',r'sarah se.*','Well-known hole north of Henties Bay.',R3),
 ('Henties Bay',r'henties ?bay|hentiesbaai','The main angling town on the coast. Permits, bait and guides are here.',['Fishing World Guide',G+'fishing-in-namibia']),('Langstrand',r'langstrand|long beach','Beach between Swakopmund and Walvis Bay.',['Rough Guides','https://www.roughguides.com/namibia/best-beaches/']),
 ('Torra Bay',r'torra ?bay( .*)?','Inside Skeleton Coast Park. The camp opens only for the summer holidays, so book first.',R3),('Terrace Bay',r'terrace ?bay( .*)?','Inside Skeleton Coast Park. Book with Namibia Wildlife Resorts.',R3)]],
('botswana','Okavango Panhandle, Shakawe',r'shakawe','place',0,['Tigerfish','Bream','Catfish','African pike'],'The best-known tigerfish water in the region. September and October are the peak months, when catfish shoals move upstream. Fish with a local guide: there are crocodiles and hippos.',['Drive South Africa','https://www.drivesouthafrica.com/?p=133854']),
('botswana','Okavango Panhandle, Nxamaseri',r'nxamaseri.*','near:-18.6,22.07',0,['Tigerfish','Bream'],'Lagoons and channels south of Shakawe. The pin is on the airstrip. Go by boat with a local guide.',['Fishing World Guide',G+'angeln-in-botswana']),
('botswana','Chobe River, Kasane',r'kasane','place',0,['Tigerfish','Catfish','Bream'],'Best from September to December. Boats and guides leave from Kasane. There are crocodiles, hippos and elephants.',['IOL Travel','https://www.iol.co.za/travel/fishing-the-chobe-and-the-zambezi-why-it-should-be-on-your-bucket-list-14879486']),
('lesotho','Maletsunyane River, Semonkong',r'semonkong( lodge)?','any',0,['Brown trout','Rainbow trout'],'Brown trout above the waterfall and rainbow trout below it. Fly fishing only, catch and release. A permit is M240 a day from Semonkong Lodge. Closed from 1 May to 31 August.',['Semonkong Lodge','https://www.semonkonglodge.com/fly-fishing-in-lesotho/']),
('lesotho','Katse Dam',r'katse lodge','any',0,['Rainbow trout','Yellowfish'],'The pin is on Katse Lodge, beside the dam. Get a permit first. The Highlands authority polices the dam and people have been arrested for fishing without one.',['GroundUp','https://www.ewn.co.za/2025/04/22/fight-over-fish-in-lesotho-s-katse-dam']),
('lesotho','Motebong Lodge',r'motebong.*','any',0,['Trout','Yellowfish'],'On Katse Dam, close to the Malibamatšo and Bokong rivers. The rivers are open in summer.',R7),
('lesotho','Bokong River, Makhangoa',r'bokong river.*','near:-29.2228,28.3602',0,['Yellowfish','Rainbow trout','Brown trout'],'A guided community camp at Makhangoa fishes this river just above Katse Dam. The pin is on the river, not at the camp. Season from about mid-November to April.',['Fly Water Travel','https://farbank.com/products/fly-water-travel-makhangoa-community-camp']),
('lesotho','Sehlabathebe',r'sehlabathebe national park','any',0,['Trout'],'The Tsoelike River near the park is named among the fishing waters of the highlands.',R7),
('swaziland','Maguga Dam',r'maguga dam','water',1,[],'A large dam in the northwest that guides name as a main angling water. Ask at the lodge which fish are there and where to get a permit.',R6),
('swaziland','Hawane Dam',r'hawane dam','water',1,['Rainbow trout'],'Guides call it the best trout water in the country. It lies in the highveld near Mbabane.',R6),
('swaziland','Malolotja Nature Reserve',r'malolotja( nature reserve)?','leisure',0,['Trout'],'Mountain rivers inside the reserve. Ask at the gate for a fishing permit.',R6),
('swaziland','Mbuluzi Game Reserve',r'mbuluzi','leisure',0,['Tilapia','Yellowfish'],'River fishing in a private reserve. Watch for crocodiles.',R6),
('swaziland','Van Eck Dam',r'van eck( dam)?','water',1,['Tilapia','Catfish'],'A lowveld dam in the southeast. Ask who manages it before you go.',R6),
('mozambique','Ponta do Ouro',r'ponta do ouro','place',0,['Pompano','Kingfish','Stumpnose'],'Surf fishing from the beach and boats to the reefs. It is a marine reserve: bottom fishing and vertical jigging are banned.',['Angler Publications','https://www.anglerpublications.co.za/?p=6434']),
('mozambique','Ponta Malongane',r'ponta malongane|malongane','any',0,['Pompano','Kingfish','Stumpnose'],'A quieter beach north of Ponta do Ouro, in the same marine reserve.',['Angler Publications','https://www.anglerpublications.co.za/?p=6434']),
('mozambique','Xai-Xai beach',r'xai.?xai','place',0,['Pompano','Stumpnose'],'Surf fishing from the long beach south of the town. The pin is on the town.',R8),
('mozambique','Inhaca Island',r'inhaca|ilha da inhaca','any',0,[],'Named among the best places in the country. Parts of the island are protected, so ask where you may fish.',R8),
('mozambique','Guinjata Bay',r'guinjata.*','any',0,[],'Boats go out to the deep reefs from here.',['FishingBooker','https://fishingbooker.com/destinations/country/mz']),
('mozambique','Pomene',r'pomene.*','any',0,['Giant trevally','Kingfish'],'Known for giant trevally from shore and boat. Remote, on sandy 4x4 roads, inside a reserve.',R9),
('mozambique','Vilankulo and the Bazaruto islands',r'vilankulos?|vilanculos','place',0,['Black marlin','Sailfish','Bonefish','Kingfish'],'Boats leave from Vilankulo. The islands are a national park, with its own fee and rules. Marlin is best from October to January.',R8),
('mozambique','Cahora Bassa',r'songo','place',1,['Tigerfish'],'A huge lake on the Zambezi with very large tigerfish. There are crocodiles and hippos. The pin is on Songo, the town at the dam wall.',['BaitYourHook','https://www.baityourhook.com/fishing-in-mozambique']),
('zimbabwe','Lake Kariba',r'kariba','place',0,['Tigerfish','Vundu catfish','Bream'],'The most famous tigerfish lake in Africa. September to November is best for tigerfish. The pin is on Kariba town, where boats and permits are.',['Fishing World Guide',G+'fishing-in-zimbabwe']),
('zimbabwe','Lake Mutirikwi',r'lake (mutirikwi|mutirikwe|kyle)','any',1,[],'The largest lake inside the country, with about 21 kinds of fish.',['Victoria Falls Guide','https://victoriafalls-guide.net/top-fishing-spots.html']),
('zimbabwe','Nyanga National Park',r'nyanga national park','any',0,['Trout'],'Cool trout dams and streams in the eastern highlands. ZimParks sells the permit there.',['Victoria Falls Guide','https://victoriafalls-guide.net/top-fishing-spots.html']),
('zimbabwe','Zambezi River, Victoria Falls',r'victoria falls','place',0,['Tigerfish','Bream'],'Go by boat with a licensed guide, above the falls. There are crocodiles and hippos.',['Victoria Falls Guide','https://victoriafalls-guide.net/top-fishing-spots.html']),
]
# provincial reserves in South Africa that sell hunts (reserves report of October 2025)
HR=['Provincial reserves report by the DA, October 2025','https://press-admin.voteda.org/wp-content/uploads/2025/10/PR_Report_Final-291025-reduced.pdf']
HUNTR=[(n,r) for n,r in [('Mpofu Nature Reserve',r'mpofu nature reserve'),('Tsolwana Nature Reserve',r'tsolwana nature reserve'),('Dwesa-Cwebe Nature Reserve',r'dwesa-cwebe nature reserve'),('Gariep Nature Reserve',r'gariep nature reserve'),('Sandveld Nature Reserve',r'sandveld nature reserve'),('Soetdoring Nature Reserve',r'soetdoring nature reserve'),('Willem Pretorius Game Reserve',r'willem pretorius game reserve'),('Loskop Dam Nature Reserve',r'loskop dam nature reserve'),('Mahushe Shongwe Game Reserve',r'mahushe shongwe game reserve'),('Nooitgedacht Dam Nature Reserve',r'nooitgedacht dam nature reserve'),('Ohrigstad Dam Nature Reserve',r'ohrigstad dam nature reserve'),('Songimvelo Game Reserve',r'songimvelo game reserve'),('Leeuwfontein Nature Reserve',r'leeuwfontein provincial nature reserve'),('Commando Drift Nature Reserve',r'commando drift.*'),('Oviston Nature Reserve',r'oviston nature reserve'),('Tussen-die-Riviere Nature Reserve',r'tussen-die-riviere.*'),('Verloren Valei Nature Reserve',r'verloren ?(valei|vallei|vlei) nature reserve|verlorenvlei')]]

# checked by eye: names on the map that are not a place to fish or hunt
BAD=r"""^(fishing harbour.*|fish cleaning.*|pereira fishing|gendev fishing group|old trout farm|.*angling border|cais manarte|.*fishing berths.*|fishing boat.*|fishing bay|trout pool falls|diving spot|flyshop.*|capital trout centre|fishing cat|hunting (and|&) fishing|southern light fishing cutter|brown trout motel|tickled trout.*|water of leith|water park|careys bay.*
|jagveld|.*air(strip|field)|jagdh.tte|no hunting sign|e = .*|.* hq|selinda safari area|tuli farms safari area|hunting hill vineyard|the hunting lodge winery|awamoa moa.*|wilsons hunting.*|african hunting dog|house hunting)$""".replace('\n','')
