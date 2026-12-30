"""Hunting farms and outfitters read one by one from their own or official pages, December 2026.
country, name, lat, lon, rough pin?, near, phone, email, page, note"""
Z='za'; N='na'; NT=['Namibia Tourism Board operator list','https://www.visitnamibia.com.na/']
FARMS=[
(Z,'Matla Mamba Safaris',-24.19515,27.57268,0,'Thabazimbi','+27 83 274 4183','info@matlamamba.co.za','https://matlamamba.co.za/',''),
(Z,'Lethabong Hunting and Safari Lodge',-24.7667,27.7333,1,'Rooiberg','+27 67 336 6463','bookings@lethabonglodge.co.za','https://lethabonglodge.co.za/',''),
(Z,'Siswati Hunting Safaris',-23.97371,27.15164,0,'Thabazimbi','+27 83 407 8662','admin@siswatigame.com','https://siswatigame.com/',''),
(Z,'Bellevue Hunting Safaris',-24.52483,27.11711,0,'Thabazimbi','+27 82 900 8606','info@bellevuehuntingsafaris.co.za','https://bellevuehuntingsafaris.co.za/',''),
(Z,'Tweerivier Game Farm',-23.6833,27.7333,1,'Lephalale','+27 82 829 4832','','https://tweerivier.com/','Hunting from April to September, on the Limpopo River.'),
(Z,'Gaspare Spanio Safaris',-23.5889,28.3853,1,'Marken','+27 82 871 5007','','https://gasparespaniosafaris.co.za/',''),
(Z,'Karoo Wild Safaris',-33.3303,24.8831,1,'Kleinpoort','+27 72 189 4588','info@karoowildsafaris.co.za','https://karoowildsafaris.co.za/',''),
(Z,'Huntershill Safaris',-31.5572,26.5533,1,'Sterkstroom','+27 45 011 0034','info@huntershillsafaris.co.za','https://huntershillsafaris.co.za/',''),
(Z,'Jericho Hunting Safaris',-31.6536,25.8047,1,'Hofmeyr','+27 79 557 0512','info@jerichohunting.com','https://jerichohunting.com/',''),
(Z,'Royal Karoo Hunting Safaris',-33.3295,24.345,1,'Steytlerville','+27 61 740 0723','','https://royalkaroo.co.za/',''),
(Z,'Symbol Safaris',-33.57782,26.02253,0,'Paterson','+27 82 461 7970','','https://symbolsafaris.co.za/',''),
(Z,'Baakensrug',-31.9625,23.7606,1,'Murraysburg','+27 82 926 9497','','https://baakensrug.com/hunting','The farm lies between Murraysburg and Nelspoort.'),
(Z,'Karoo Biltong Jag, Panorama',-30.0807,24.6588,1,'Petrusville','+27 83 262 1891','mhhs@mweb.co.za','https://karoobiltongjag.co.za/','Biltong hunting.'),
(Z,'Karoo Springbok, Kleinkraanvoëlkuil',-32.49967,22.9186,1,'Beaufort West','','','https://karoospringbok.yolasite.com/','Springbok hunting about 40 km from Beaufort West.'),
(Z,'Nyama Safaris',-29.9443,23.6759,1,'Strydenburg','+27 83 456 5524','nyama.safaris@gmail.com','https://nyamasafaris.yolasite.com/','The farm lies between Hopetown and Strydenburg.'),
(Z,'De Wagendrift Game Farm',-25.38313,29.40808,0,'','','','https://dewagendriftgamefarm.co.za/',''),
(Z,'Reedbuck Game Farm',-26.72175,30.66717,0,'Amsterdam','','','https://reedbuckcoza.wordpress.com/','The farm’s page dates from 2019, so check first that it is still open.'),
(Z,'Bergplaats Game Farm',-32.31882,22.00103,0,'Beaufort West','+27 83 225 4325','','https://bergplaats.co.za/',''),
(Z,'Witkop Safaris',-28.2958,27.9522,1,'Paul Roux','','','https://witkopsafaris.com/',''),
(Z,'Moredou Jagplaas',-27.1934,25.332,1,'Schweizer-Reneke','+27 84 736 0123','besprekings@jaglekker.co.za','https://jaglekker.co.za/','Bookings go through the agent Jaglekker.'),
(Z,'Rugania Game Park',-25.77131,27.067,0,'Koster','+27 84 736 0123','besprekings@jaglekker.co.za','https://jaglekker.co.za/','Bookings go through the agent Jaglekker.'),
(Z,'Springboknek',-27.9207,24.8359,1,'Jan Kempdorp','','','','A hunting place named by a Voetpad user. An official map shows Springboknek as a farm area at Jan Kempdorp. We have no contact details yet.'),
(N,"Sophienhof's Hunting Safaris",-20.1119,16.1567,1,'Outjo','+264 67 313 1163','','',''),
(N,'KBS Hunting Safaris',-19.6284,14.8434,1,'Kamanjab','+264 81 129 6936','','',''),
(N,'Onduri Hunting Safaris',-20.1119,16.1567,1,'Outjo','+264 67 312 125','onduri@iway.na','',''),
(N,'Okatjeru Hunting Safaris',-22.5776,17.0773,1,'Windhoek','+264 62 540 411','info@okatjeru.com','',''),
(N,'Quality Hunting Safaris',-21.4174,15.9514,1,'Omaruru','+264 81 163 6784','','','On the farm Kassandara.'),
(N,'Quatro Hunting Safaris',-24.6313,17.9666,1,'Mariental','+264 63 240 777','quatro@iway.na','',''),
(N,'Scheidthof Hunting Safaris',-22.5776,17.0773,1,'Windhoek','+264 62 581 884','','','On the D1506 road.'),
(N,'Otjimbuku Hunting Farm',-21.9792,16.9128,1,'Okahandja','+264 62 549 060','otjimbuk@iway.na','',''),
(N,'Ondombo Hunting and Guest Farm',-20.8871,16.1903,1,'Kalkfeld','+264 67 290 009','','',''),
(N,'Okondura Nord',-21.9359,15.8541,1,'Karibib','+264 62 503 983','okondura@mweb.com.na','',''),
(N,'Westfalen Hunting Safaris',-20.1119,16.1567,1,'Outjo','','westfalenhs@gmail.com','https://namibianhuntingsafaris.com/',''),
]
# lists kept by others, for farms we do not have. We link and do not copy.
MORE={'za':[['Farmer to Hunter','https://f2h.co.za/listings/'],['Jaglekker','https://jaglekker.co.za/'],['Professional Hunters’ Association of South Africa','https://phasa.co.za/']],
'na':[['Namibia Professional Hunting Association','https://www.napha-namibia.com/']]}
RIGHTS={'Songimvelo Game Reserve','Nooitgedacht Dam Nature Reserve'}
