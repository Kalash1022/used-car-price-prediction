# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-d35c47b5b4f3a7ac`

- Quan sát đầu vào: 40995
- Mẫu xe cũ 4–9 chỗ được giữ: 39431
- Quan sát bị loại: 1564
- Nhóm tin riêng biệt: 39431

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| cross_split_duplicate_candidate_unverified | 370 |
| description_conflict_seats | 427 |
| description_conflict_year | 178 |
| price_ambiguous_description | 31 |
| price_conflict_description | 583 |
| price_damaged_vehicle | 1 |
| price_out_of_range_low | 1 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| description_ambiguous_engine_capacity_l | 2 |
| description_ambiguous_fuel | 96 |
| description_ambiguous_mileage | 28 |
| description_ambiguous_seats | 57 |
| description_ambiguous_transmission | 19 |
| description_ambiguous_year | 4 |
| description_conflict_engine_capacity_l | 27 |
| description_conflict_fuel | 272 |
| description_conflict_mileage | 1398 |
| description_conflict_transmission | 176 |
| description_filled_engine_capacity_l | 715 |
| description_filled_mileage | 540 |
| description_filled_seats | 201 |
| description_filled_transmission | 1 |
| description_suspicious_engine_capacity_l | 2 |
| engine_capacity_inferred_reference | 25 |
| mileage_high_review | 90 |
| mileage_not_used_unverified_or_conflicting | 5173 |
| mileage_zero_unverified | 3775 |
| older_vehicle_low_mileage | 4687 |
| price_corrected_from_description | 1 |
| price_low_review | 412 |

`older_vehicle_low_mileage`: tuổi xe >= 2 và kilomet < 1.000. Giữ nguyên giá trị nguồn, không tự nhân kilomet.

## Dữ liệu thiếu trong tập được giữ

| Trường | Số thiếu | Tỷ lệ |
| --- | ---: | ---: |
| source | 0 | 0.0% |
| listing_id | 0 | 0.0% |
| title | 0 | 0.0% |
| brand | 0 | 0.0% |
| model | 0 | 0.0% |
| year | 0 | 0.0% |
| price | 0 | 0.0% |
| mileage | 5176 | 13.1% |
| fuel | 0 | 0.0% |
| transmission | 3 | 0.0% |
| body_type | 3597 | 9.1% |
| origin | 5890 | 14.9% |
| location | 0 | 0.0% |
| seller_type | 19037 | 48.3% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 7 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 21304 | 54.0% |
| trim | 17895 | 45.4% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 18118 |
| chotot | 16318 |
| oto | 4995 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Acura | 17 |
| Alfa Romeo | 1 |
| Asia | 4 |
| Aston Martin | 1 |
| Audi | 327 |
| BAIC | 1 |
| BMW | 847 |
| BYD | 42 |
| Baic | 8 |
| Bentley | 64 |
| Cadillac | 24 |
| Changan | 1 |
| Chery | 9 |
| Chevrolet | 936 |
| Chrysler | 2 |
| Citroen | 5 |
| Daewoo | 257 |
| Daihatsu | 15 |
| Dodge | 2 |
| Dongben | 3 |
| Dongfeng | 5 |
| Fiat | 18 |
| Ford | 3898 |
| GAC | 6 |
| GMC | 1 |
| Gaz | 1 |
| Geely | 21 |
| Haima | 6 |
| Honda | 1634 |
| Hummer | 1 |
| Hyundai | 3923 |
| Hãng khác | 23 |
| Infiniti | 13 |
| Isuzu | 143 |
| Jaecoo | 3 |
| Jaguar | 35 |
| Jeep | 41 |
| Kenbo | 1 |
| Kia | 3667 |
| Lada | 1 |
| Lamborghini | 2 |
| Land Rover | 374 |
| Lexus | 1078 |
| Lifan | 3 |
| Lincoln | 5 |
| Luxgen | 13 |
| Lynk & Co | 17 |
| Lynk&Co | 4 |
| MG | 320 |
| Maserati | 20 |
| Maybach | 3 |
| Mazda | 2278 |
| Mekong | 7 |
| Mercedes Benz | 3521 |
| Mini | 122 |
| Mitsubishi | 2729 |
| Nissan | 440 |
| Omoda | 15 |
| Peugeot | 400 |
| Porsche | 466 |
| RAM | 3 |
| Renault | 4 |
| Rolls Royce | 27 |
| Rolls-Royce | 5 |
| SYM | 2 |
| Samsung | 5 |
| Scion | 2 |
| Skoda | 18 |
| Ssangyong | 14 |
| Subaru | 74 |
| Suzuki | 573 |
| Teraco | 1 |
| Toyota | 8139 |
| UAZ | 1 |
| VinFast | 2246 |
| Volkswagen | 320 |
| Volvo | 160 |
| Wuling | 7 |
| Zotye | 6 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 6 |
| 06 | 12 |
| 08 | 2 |
| 1 Series | 15 |
| 1500 | 3 |
| 2 | 174 |
| 2 Series | 14 |
| 2008 | 64 |
| 208 | 4 |
| 3 | 570 |
| 3 Series | 224 |
| 3008 | 143 |
| 300C | 1 |
| 307 | 1 |
| 320i | 41 |
| 323 | 11 |
| 330i | 1 |
| 4 Runner | 7 |
| 4 Series | 50 |
| 405 | 1 |
| 408 | 32 |
| 430i | 11 |
| 5 | 73 |
| 5 Door | 1 |
| 5 Series | 114 |
| 500 | 2 |
| 5008 | 85 |
| 508 | 8 |
| 520i | 15 |
| 523i | 1 |
| 528i | 4 |
| 530i | 3 |
| 6 | 152 |
| 6 Series | 3 |
| 620 | 3 |
| 626 | 17 |
| 7 Series | 88 |
| 730Li | 10 |
| 735i | 4 |
| 740Li | 1 |
| 7X | 1 |
| 8 Series | 1 |
| 86 | 1 |
| 911 | 8 |
| A Class | 3 |
| A class | 10 |
| A1 | 8 |
| A2 | 2 |
| A3 | 4 |
| A35 | 1 |
| A4 | 46 |
| A5 | 10 |
| A6 | 44 |
| A7 | 8 |
| A7 Sportback | 1 |
| A8 | 8 |
| A8L | 5 |
| AMG | 5 |
| AMG G63 | 6 |
| AMG GLB 35 | 2 |
| AMG GLE 53 | 2 |
| AMG GT | 9 |
| AMG GT 53 | 1 |
| APV | 3 |
| Accent | 600 |
| Accord | 51 |
| Albea | 4 |
| Allion | 1 |
| Almera | 36 |
| Alphard | 50 |
| Altima | 2 |
| Atto 3 | 5 |
| Attrage | 348 |
| Avante | 51 |
| Avanza | 46 |
| Avanza Premio | 93 |
| Aveo | 127 |
| Aygo | 7 |
| Azera | 1 |
| B class | 1 |
| BR V | 24 |
| BR-V | 45 |
| BT 50 | 50 |
| BT-50 | 15 |
| BT50 | 66 |
| Beetle | 8 |
| Beijing X7 | 9 |
| Bentayga | 7 |
| Bingo | 3 |
| Bluebird | 5 |
| Brio | 73 |
| C class | 732 |
| C180 | 8 |
| C200 | 68 |
| C230 | 1 |
| C250 | 21 |
| C300 | 60 |
| C43 | 6 |
| C5 | 15 |
| CD5 | 8 |
| CJ | 2 |
| CL | 1 |
| CLA 200 | 2 |
| CLA 250 | 4 |
| CLA Class | 18 |
| CLA class | 16 |
| CLK 300 | 1 |
| CLS 350 | 1 |
| CLS Class | 1 |
| CLS class | 4 |
| CRV | 561 |
| CX 3 | 18 |
| CX 30 | 32 |
| CX 8 | 106 |
| CX 9 | 3 |
| CX-3 | 7 |
| CX-30 | 24 |
| CX-8 | 52 |
| CX-9 | 1 |
| CX3 | 29 |
| CX5 | 637 |
| CX8 | 126 |
| CX9 | 2 |
| Camaro | 1 |
| Camry | 951 |
| Captiva | 137 |
| Carens | 189 |
| Carnival | 678 |
| Cayenne | 145 |
| Cefiro | 1 |
| Celerio | 23 |
| Centennial | 1 |
| Cerato | 323 |
| Cerato Koup | 7 |
| Cherokee | 1 |
| Chevyvan | 1 |
| Ciaz | 20 |
| Citivan | 5 |
| City | 373 |
| Civic | 358 |
| Clarus | 1 |
| Click | 4 |
| Clubman | 9 |
| Colorado | 125 |
| Continental | 13 |
| Convertible | 4 |
| Coolray | 6 |
| Cooper | 65 |
| Cooper S | 39 |
| Corolla | 35 |
| Corolla Altis | 344 |
| Corolla Cross | 414 |
| Corona | 11 |
| Countryman | 4 |
| County | 1 |
| Cressida | 7 |
| Creta | 140 |
| Crown | 11 |
| Cruze | 159 |
| Cullinan | 5 |
| Custin | 155 |
| D-Max | 13 |
| DB X30 | 1 |
| DB11 | 1 |
| DS3 | 5 |
| Defender | 18 |
| Destinator | 36 |
| Discovery | 6 |
| Discovery Sport | 12 |
| Dmax | 43 |
| Doblo | 3 |
| Dolphin | 1 |
| Dòng khác | 296 |
| E Pace | 1 |
| E Vitara | 1 |
| E class | 403 |
| E-tron GT | 1 |
| E180 | 8 |
| E200 | 42 |
| E250 | 5 |
| E280 | 1 |
| E300 | 22 |
| EC VAN | 3 |
| EC40 | 6 |
| EQB | 8 |
| EQE | 1 |
| EQS | 20 |
| EQS SUV | 1 |
| ES | 95 |
| ES 250 | 17 |
| ES 300h | 2 |
| EX | 1 |
| EX5 | 1 |
| EXR | 1 |
| EcoSport | 274 |
| Elantra | 226 |
| Eon | 2 |
| Equus | 3 |
| Ertiga | 143 |
| Escalade | 23 |
| Escape | 115 |
| Everest | 1149 |
| Explorer | 116 |
| F 150 | 3 |
| F-150 | 2 |
| F-Pace | 7 |
| F-Pace Prestigate | 1 |
| F0 | 1 |
| F150 | 3 |
| Fadil | 266 |
| Fiesta | 76 |
| Fj Cruiser | 3 |
| Fj cruiser | 4 |
| Fluence | 1 |
| Flying Spur | 34 |
| Focus | 174 |
| Forester | 60 |
| Forte | 35 |
| Fortuner | 1291 |
| Freelander | 2 |
| Fronx | 6 |
| G Class | 4 |
| G class | 39 |
| G37 | 1 |
| G50 | 17 |
| G580 EQ | 2 |
| G63 | 1 |
| GL | 25 |
| GL 500 | 1 |
| GL 550 | 2 |
| GL Class | 17 |
| GLA 200 | 2 |
| GLA 250 | 2 |
| GLA Class | 9 |
| GLA class | 9 |
| GLB | 25 |
| GLB 200 | 8 |
| GLB 35 | 1 |
| GLC | 670 |
| GLC 200 | 67 |
| GLC 250 | 21 |
| GLC 300 | 100 |
| GLC Class | 78 |
| GLE 450 | 8 |
| GLE 53 | 1 |
| GLE Class | 37 |
| GLK 250 | 1 |
| GLK 280 | 2 |
| GLK 300 | 1 |
| GLK Class | 35 |
| GLS | 128 |
| GLS 400 | 3 |
| GLS 450 | 17 |
| GLS Class | 13 |
| GS | 13 |
| GS 300 | 1 |
| GS8 | 1 |
| GT | 1 |
| GT Coupe | 1 |
| GT53 | 2 |
| GX | 72 |
| GX 460 | 9 |
| GX 470 | 1 |
| Genesis | 4 |
| Gentra | 58 |
| GentraX | 4 |
| Getz | 63 |
| Ghibli | 3 |
| Ghost | 14 |
| Gladiator | 1 |
| Gold | 1 |
| Golf | 7 |
| GranCabrio | 1 |
| Grand Caravan | 1 |
| Grand Cheroke | 1 |
| Grand Cherokee | 1 |
| Grand Livina | 7 |
| Grand Starex | 52 |
| Grand Voyager | 1 |
| Grand cherokee | 1 |
| Grand i10 | 368 |
| Grand livina | 5 |
| Grand vitara | 8 |
| Grandis | 69 |
| Granvia | 2 |
| Grecale | 2 |
| H2 | 1 |
| HR-V | 43 |
| HRV | 61 |
| HS | 24 |
| Han | 4 |
| Herio Green | 2 |
| Hi Lander | 1 |
| Hi lander | 29 |
| Hiace | 44 |
| Highlander | 10 |
| Hilux | 128 |
| Hongguang Mini EV | 2 |
| Huge | 1 |
| IQ | 2 |
| IS | 16 |
| Innova | 1527 |
| Innova Cross | 84 |
| Ioniq 5 | 2 |
| J7 | 2 |
| J7 PHEV | 1 |
| Jaecoo J7 | 2 |
| Jazz | 29 |
| Jetta | 1 |
| Jimny | 6 |
| Jolie | 82 |
| Journey | 1 |
| Juke | 5 |
| K3 | 195 |
| K5 | 41 |
| Khác | 2 |
| Kicks | 27 |
| Kodiaq | 1 |
| Kona | 154 |
| Kushaq | 6 |
| Kyron | 1 |
| L300 | 1 |
| LM | 31 |
| LM 300h | 1 |
| LM500h | 1 |
| LS | 43 |
| LS 500 | 3 |
| LS 600 | 1 |
| LUX A2.0 | 30 |
| LUX SA2.0 | 18 |
| LX | 223 |
| LX 570 | 26 |
| LX 600 | 15 |
| LX570 | 1 |
| Lacetti | 86 |
| Lancer | 21 |
| Land Cruiser | 281 |
| Land Cruiser LC300 | 7 |
| Land Cruiser Prado | 56 |
| Lanos | 26 |
| Laser | 45 |
| Latitude | 1 |
| Legacy | 2 |
| Leganza | 2 |
| Levante | 13 |
| Libero | 1 |
| Limo Green | 102 |
| Liteace | 1 |
| Livina | 5 |
| Lux A 2.0 | 110 |
| Lux A2.0 | 106 |
| Lux SA 2.0 | 113 |
| Lux SA2.0 | 68 |
| Lynk & Co 06 | 1 |
| M Class | 1 |
| M3 | 3 |
| M4 | 5 |
| M6 | 8 |
| M7 | 6 |
| M8 | 4 |
| MB | 4 |
| MB 100 | 1 |
| MDX | 12 |
| MG 5 | 15 |
| MG4 | 43 |
| MG5 | 61 |
| MG7 | 2 |
| MGZS | 18 |
| ML 350 | 1 |
| ML Class | 6 |
| MPV | 1 |
| MPV 7 | 9 |
| MU-X | 19 |
| Macan | 205 |
| Magnus | 8 |
| Matiz | 69 |
| Maybach | 18 |
| Maybach GLS 480 | 6 |
| Maybach S400 | 1 |
| Maybach S450 | 28 |
| Mazda 2 | 20 |
| Mazda 3 | 116 |
| Mazda 6 | 34 |
| Megane | 1 |
| Mini EV LV2 | 1 |
| Minio Green | 13 |
| Mirage | 31 |
| Mondeo | 31 |
| Monjaro | 14 |
| Morning | 717 |
| Mu X | 22 |
| Mulsanne | 10 |
| Murano | 3 |
| Musso | 4 |
| Mustang | 16 |
| Mustang Mach-E | 1 |
| NX | 57 |
| NX 200T | 2 |
| NX 300 | 1 |
| Navara | 161 |
| Navigator | 5 |
| Nerio Green | 1 |
| New Beetle | 10 |
| NewMG5 | 2 |
| Nubira | 19 |
| Odyssey | 11 |
| Omoda C5 | 2 |
| Opirus | 1 |
| Optima | 21 |
| Orlando | 24 |
| Outback | 6 |
| Outlander | 207 |
| Outlander Sport | 6 |
| Pajero | 57 |
| Pajero Sport | 174 |
| Palisade | 27 |
| Panamera | 100 |
| Passat | 15 |
| Patrol | 2 |
| Peugeot 2008 | 11 |
| Peugeot 208 | 1 |
| Peugeot 3008 | 25 |
| Peugeot 408 | 9 |
| Peugeot 5008 | 13 |
| Phantom | 11 |
| Picanto | 20 |
| Pick up | 5 |
| Pilot | 2 |
| Polo | 21 |
| Porsche 911 | 1 |
| Prado | 168 |
| Premacy | 10 |
| Premio | 3 |
| President | 2 |
| Previa | 2 |
| Pride | 15 |
| Pronto | 3 |
| Punto | 1 |
| Q2 | 12 |
| Q3 | 20 |
| Q45 | 1 |
| Q5 | 77 |
| Q7 | 44 |
| Q8 | 17 |
| QKR | 1 |
| QM5 | 1 |
| QQ3 | 3 |
| QX60 | 5 |
| QX80 | 5 |
| Qashqai | 3 |
| Quattro | 1 |
| Quattroporte | 1 |
| R Class | 4 |
| R class | 2 |
| RAV4 | 18 |
| RC | 1 |
| RDX | 1 |
| RX | 381 |
| RX 200T | 1 |
| RX 300 | 14 |
| RX 350 | 39 |
| RX 350L | 2 |
| RX 350h | 5 |
| RX 400 | 1 |
| RX 450h | 1 |
| RX 500h | 1 |
| RX5 | 15 |
| Raize | 163 |
| Range Rover | 215 |
| Range Rover Evoque | 63 |
| Range Rover Sport | 31 |
| Range Rover Velar | 23 |
| Range Rover Vogue | 1 |
| Ranger | 1486 |
| Rasheen | 1 |
| Ray | 4 |
| Rexton | 3 |
| Rio | 68 |
| Rogue | 1 |
| Rondo | 77 |
| Routan | 2 |
| Rush | 61 |
| S class | 455 |
| S400 | 3 |
| S450 | 51 |
| S450L | 18 |
| S5 | 1 |
| S500 | 1 |
| S60 | 2 |
| S63 | 3 |
| S90 | 23 |
| SC | 1 |
| SL Class | 1 |
| SM3 | 3 |
| SM5 | 1 |
| SRM 868 | 1 |
| SRM X30 | 1 |
| SRX | 1 |
| SantaFe | 822 |
| Savana | 1 |
| Savrin | 1 |
| Scirocco | 11 |
| Seal | 8 |
| Seal 5 | 5 |
| Sealion 6 | 7 |
| Sealion 8 | 2 |
| Sedona | 312 |
| Seltos | 206 |
| Sentra | 1 |
| Sharan | 2 |
| Siena | 6 |
| Sienna | 76 |
| Slavia | 7 |
| Soluto | 117 |
| Sonata | 23 |
| Sonet | 175 |
| Sorento | 308 |
| Soul | 4 |
| Spark | 239 |
| Spectra | 14 |
| Sportage | 125 |
| Sprinter | 24 |
| Starex | 51 |
| Stargazer | 199 |
| Stavic | 1 |
| Sunny | 41 |
| Super Carry Van | 8 |
| Swift | 121 |
| T-Cross | 7 |
| T300 | 3 |
| TSX | 1 |
| TT | 20 |
| Tacoma | 1 |
| Taycan | 7 |
| Teana | 27 |
| Tempra | 1 |
| Tera-V | 1 |
| Teramont | 47 |
| Teramont X | 21 |
| Terios | 5 |
| Terra | 37 |
| Terracan | 2 |
| Terrano | 8 |
| Territory | 238 |
| Tiguan | 27 |
| Tiguan Allspace | 1 |
| Tiida | 1 |
| Tivoli | 2 |
| Touareg | 12 |
| Tourneo | 58 |
| Trailblazer | 55 |
| Trajet | 1 |
| Transit | 63 |
| Traveller | 2 |
| Trax | 6 |
| Tribeca | 3 |
| Tribute | 1 |
| Triton | 282 |
| Trooper | 4 |
| Tucson | 460 |
| Tundra | 2 |
| U7 | 7 |
| Urus | 2 |
| V Class | 13 |
| V class | 26 |
| V220 | 1 |
| V250 | 7 |
| V5 | 1 |
| VF MPV 7 | 6 |
| VF MPV7 | 1 |
| VF e34 | 22 |
| VF2 | 12 |
| VF3 | 370 |
| VF5 | 146 |
| VF5 Plus | 54 |
| VF6 | 171 |
| VF7 | 88 |
| VF8 | 353 |
| VF8 Lux | 1 |
| VF9 | 120 |
| VFe34 | 17 |
| Van | 1 |
| Vaneo | 1 |
| Veloster | 12 |
| Veloz | 174 |
| Veloz Cross | 247 |
| Venue | 36 |
| Venza | 51 |
| Veracruz | 2 |
| Verna | 10 |
| Vesta | 1 |
| Viloran | 128 |
| Vios | 1051 |
| Vista | 1 |
| Vitara | 19 |
| Vito | 7 |
| Vivant | 23 |
| WRX | 2 |
| Wagon R+ | 2 |
| Wigo | 236 |
| Windstar | 1 |
| Wish | 1 |
| Wraith | 2 |
| Wrangler | 31 |
| X Trail | 26 |
| X trail | 32 |
| X1 | 9 |
| X2 | 2 |
| X3 | 45 |
| X4 | 22 |
| X5 | 44 |
| X6 | 44 |
| X7 | 38 |
| XC40 | 7 |
| XC60 | 90 |
| XC90 | 32 |
| XE | 2 |
| XF | 17 |
| XG | 1 |
| XJ series | 7 |
| XL 7 | 123 |
| XL 7 Hybrid | 5 |
| XL7 | 74 |
| XLV | 2 |
| XV | 1 |
| Xb | 1 |
| Xd | 1 |
| Xforce | 174 |
| Xpander | 1033 |
| Xpander Cross | 172 |
| Yaris | 216 |
| Yaris Cross | 127 |
| Z8 | 1 |
| ZDX | 2 |
| ZS | 47 |
| Zace | 100 |
| Zinger | 18 |
| i10 | 366 |
| i20 | 31 |
| i30 | 46 |
| i8 | 9 |
| mu-X | 4 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1982 | 1 |
| 1984 | 3 |
| 1986 | 2 |
| 1987 | 4 |
| 1988 | 3 |
| 1989 | 15 |
| 1990 | 12 |
| 1991 | 3 |
| 1992 | 16 |
| 1993 | 15 |
| 1994 | 10 |
| 1995 | 19 |
| 1996 | 15 |
| 1997 | 19 |
| 1998 | 23 |
| 1999 | 23 |
| 2000 | 40 |
| 2001 | 63 |
| 2002 | 90 |
| 2003 | 193 |
| 2004 | 245 |
| 2005 | 286 |
| 2006 | 215 |
| 2007 | 474 |
| 2008 | 650 |
| 2009 | 861 |
| 2010 | 787 |
| 2011 | 657 |
| 2012 | 440 |
| 2013 | 637 |
| 2014 | 1059 |
| 2015 | 1386 |
| 2016 | 2101 |
| 2017 | 1788 |
| 2018 | 2444 |
| 2019 | 3195 |
| 2020 | 2700 |
| 2021 | 3346 |
| 2022 | 4571 |
| 2023 | 3279 |
| 2024 | 3570 |
| 2025 | 3264 |
| 2026 | 907 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 209 |
| Ba Đình - Hà Nội | 5 |
| Biên Hòa - Đồng Nai | 3 |
| Buôn Ma Thuột - Đắk Lắk | 1 |
| Buôn Đôn - Đắk Lắk | 1 |
| Bà Rịa - Vũng Tàu | 192 |
| Bà Rịa Vũng Tàu | 132 |
| Bình Dương | 1648 |
| Bình Giang - Hải Dương | 2 |
| Bình Lục - Hà Nam | 1 |
| Bình Phước | 199 |
| Bình Thuận | 65 |
| Bình Thạnh - Tp.HCM | 25 |
| Bình Thủy - Cần Thơ | 1 |
| Bình Tân - Tp.HCM | 22 |
| Bình Định | 68 |
| Bù Gia Mập - Bình Phước | 1 |
| Bù Đăng - Bình Phước | 1 |
| Bạc Liêu | 19 |
| Bảo Lộc - Lâm Đồng | 41 |
| Bắc Giang | 85 |
| Bắc Giang - Bắc Giang | 1 |
| Bắc Kạn | 3 |
| Bắc Ninh | 156 |
| Bắc Ninh - Bắc Ninh | 1 |
| Bắc Từ Liêm - Hà Nội | 151 |
| Bến Cát - Bình Dương | 15 |
| Bến Tre | 35 |
| Bố Trạch - Quảng Bình | 2 |
| Cam Lộ - Quảng Trị | 1 |
| Cam Ranh - Khánh Hòa | 1 |
| Can Lộc - Hà Tĩnh | 5 |
| Cao Bằng | 8 |
| Cao Phong - Hòa Bình | 1 |
| Châu Thành - Tiền Giang | 10 |
| Châu Thành - Đồng Tháp | 1 |
| Chương Mỹ - Hà Nội | 3 |
| Cà Mau | 39 |
| Cà Mau - Cà Mau | 1 |
| Cần Thơ | 790 |
| Cầu Giấy - Hà Nội | 1027 |
| Cẩm Xuyên - Hà Tĩnh | 1 |
| Củ Chi - Tp.HCM | 2 |
| Duy Tiên - Hà Nam | 1 |
| Dĩ An - Bình Dương | 6 |
| Gia Bình - Bắc Ninh | 1 |
| Gia Lai | 338 |
| Gia Lâm - Hà Nội | 1 |
| Gio Linh - Quảng Trị | 1 |
| Gò Vấp - Tp.HCM | 35 |
| Hai Bà Trưng - Hà Nội | 9 |
| Hiệp Hòa - Bắc Giang | 2 |
| Hoa Lư - Ninh Bình | 1 |
| Hoài Đức - Hà Nội | 11 |
| Hoàn Kiếm - Hà Nội | 2 |
| Hoàng Mai - Hà Nội | 165 |
| Hoằng Hóa - Thanh Hóa | 2 |
| Hà Giang | 38 |
| Hà Nam | 40 |
| Hà Nội | 11343 |
| Hà Trung - Thanh Hóa | 2 |
| Hà Tĩnh | 113 |
| Hà Tĩnh - Hà Tĩnh | 5 |
| Hà Đông - Hà Nội | 102 |
| Hòa Bình | 32 |
| Hòa Bình - Hòa Bình | 2 |
| Hòa Thành - Tây Ninh | 3 |
| Hóc Môn - Tp.HCM | 19 |
| Hưng Yên | 107 |
| Hương Sơn - Hà Tĩnh | 2 |
| Hướng Hóa - Quảng Trị | 1 |
| Hạ Hòa - Phú Thọ | 2 |
| Hạ Long - Quảng Ninh | 5 |
| Hải An - Hải Phòng | 1 |
| Hải Châu - Đà Nẵng | 1 |
| Hải Dương | 135 |
| Hải Dương - Hải Dương | 1 |
| Hải Phòng | 731 |
| Hậu Giang | 38 |
| Hậu Lộc - Thanh Hóa | 2 |
| Hồng Bàng - Hải Phòng | 2 |
| Khoái Châu - Hưng Yên | 115 |
| Khánh Hòa | 198 |
| Kiên Giang | 72 |
| Kon Tum | 32 |
| Lai Châu | 1 |
| Liên Chiểu - Đà Nẵng | 3 |
| Long An | 129 |
| Long Biên - Hà Nội | 158 |
| Long Thành - Đồng Nai | 4 |
| Long Xuyên - An Giang | 1 |
| Lào Cai | 43 |
| Lâm Đồng | 381 |
| Lê Chân - Hải Phòng | 3 |
| Lương Tài - Bắc Ninh | 1 |
| Lạng Sơn | 18 |
| Lạng Sơn - Lạng Sơn | 1 |
| Lệ Thủy - Quảng Bình | 9 |
| Minh Hóa - Quảng Bình | 2 |
| Mê Linh - Hà Nội | 4 |
| Nam Từ Liêm - Hà Nội | 126 |
| Nam Định | 111 |
| Nam Định - Nam Định | 2 |
| Nghi Xuân - Hà Tĩnh | 1 |
| Nghệ An | 354 |
| Ngô Quyền - Hải Phòng | 1 |
| Ngũ Hành Sơn - Đà Nẵng | 1 |
| Nha Trang - Khánh Hòa | 3 |
| Nhà Bè - Tp.HCM | 1 |
| Ninh Bình | 89 |
| Ninh Bình - Ninh Bình | 1 |
| Ninh Thuận | 19 |
| Núi Thành - Quảng Nam | 1 |
| Phan Thiết - Bình Thuận | 1 |
| Phú Lộc - Thừa Thiên Huế | 1 |
| Phú Mỹ - Bà Rịa Vũng Tàu | 1 |
| Phú Thọ | 285 |
| Phú Yên | 55 |
| Phúc Thọ - Hà Nội | 1 |
| Phủ Lý - Hà Nam | 1 |
| Plei Ku - Gia Lai | 31 |
| Quy Nhơn - Bình Định | 1 |
| Quảng Bình | 55 |
| Quảng Nam | 94 |
| Quảng Ngãi | 52 |
| Quảng Ngãi - Quảng Ngãi | 3 |
| Quảng Ninh | 192 |
| Quảng Ninh - Quảng Bình | 3 |
| Quảng Trạch - Quảng Bình | 2 |
| Quảng Trị | 23 |
| Quảng Trị - Quảng Trị | 1 |
| Quảng Xương - Thanh Hóa | 1 |
| Quận 1 - Tp.HCM | 3 |
| Quận 10 - Tp.HCM | 25 |
| Quận 11 - Tp.HCM | 1 |
| Quận 12 - Tp.HCM | 14 |
| Quận 2 - Tp.HCM | 97 |
| Quận 3 - Tp.HCM | 2 |
| Quận 4 - Tp.HCM | 1 |
| Quận 6 - Tp.HCM | 7 |
| Quận 7 - Tp.HCM | 543 |
| Quận 8 - Tp.HCM | 20 |
| Quận 9 - Tp.HCM | 41 |
| Rạch Giá - Kiên Giang | 1 |
| Sa Đéc - Đồng Tháp | 2 |
| Sóc Sơn - Hà Nội | 13 |
| Sóc Trăng | 21 |
| Sông Hinh - Phú Yên | 1 |
| Sơn La | 26 |
| Sơn La - Sơn La | 1 |
| Sơn Trà - Đà Nẵng | 2 |
| TP Hồ Chí Minh | 12427 |
| Thanh Hóa | 250 |
| Thanh Hóa - Thanh Hóa | 3 |
| Thanh Xuân - Hà Nội | 142 |
| Thuận An - Bình Dương | 23 |
| Thái Bình | 121 |
| Thái Bình - Thái Bình | 1 |
| Thái Nguyên | 156 |
| Thái Nguyên - Thái Nguyên | 1 |
| Thạch Hà - Hà Tĩnh | 1 |
| Thạch Thành - Thanh Hóa | 2 |
| Thủ Dầu Một - Bình Dương | 4 |
| Thủ Đức - Tp.HCM | 180 |
| Thủy Nguyên - Hải Phòng | 3 |
| Thừa Thiên Huế | 122 |
| Tiền Giang | 124 |
| Triệu Sơn - Thanh Hóa | 1 |
| Trà Vinh | 25 |
| Tuy Hòa - Phú Yên | 2 |
| Tuyên Quang | 33 |
| Tuyên Quang - Tuyên Quang | 1 |
| Tân An - Long An | 1 |
| Tân Biên - Tây Ninh | 1 |
| Tân Bình - Tp.HCM | 17 |
| Tân Kỳ - Nghệ An | 1 |
| Tân Phú - Tp.HCM | 51 |
| Tân Phú - Đồng Nai | 2 |
| Tây Hồ - Hà Nội | 22 |
| Tây Ninh | 178 |
| Tĩnh Gia - Thanh Hóa | 5 |
| Từ Sơn - Bắc Ninh | 5 |
| Vinh - Nghệ An | 23 |
| Việt Trì - Phú Thọ | 3 |
| Vĩnh Long | 69 |
| Vĩnh Phúc | 155 |
| Vũ Quang - Hà Tĩnh | 2 |
| Yên Bái | 23 |
| Ân Thi - Hưng Yên | 4 |
| Đa Krông - Quảng Trị | 1 |
| Đan Phượng - Hà Nội | 4 |
| Điện Biên | 20 |
| Đoan Hùng - Phú Thọ | 28 |
| Đà Lạt - Lâm Đồng | 1 |
| Đà Nẵng | 1046 |
| Đông Anh - Hà Nội | 18 |
| Đông Sơn - Thanh Hóa | 12 |
| Đăk Nông | 22 |
| Đắk Lắk | 1098 |
| Đắk Nông | 41 |
| Đống Đa - Hà Nội | 16 |
| Đồ Sơn - Hải Phòng | 2 |
| Đồng Hới - Quảng Bình | 4 |
| Đồng Nai | 1025 |
| Đồng Tháp | 60 |
| Đồng Xoài - Bình Phước | 57 |
| Đức Thọ - Hà Tĩnh | 6 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| convertible | 12 |
| convertible/cabriolet | 61 |
| coupe | 120 |
| coupe (2 cửa) | 35 |
| crossover | 1605 |
| hatchback | 2968 |
| kiểu dáng khác | 92 |
| mpv | 2237 |
| mui trần | 15 |
| pickup | 2371 |
| sedan | 10116 |
| sport car | 6 |
| suv | 14920 |
| unknown | 3597 |
| van | 237 |
| van/minivan | 1035 |
| wagon | 1 |
| xe tải | 3 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 1256 |
| 5 | 24525 |
| 6 | 414 |
| 7 | 11402 |
| 8 | 1694 |
| 9 | 140 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 6376 |
| electric | 1604 |
| gasoline | 30551 |
| hybrid | 900 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 20394 |
| unknown | 19037 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
