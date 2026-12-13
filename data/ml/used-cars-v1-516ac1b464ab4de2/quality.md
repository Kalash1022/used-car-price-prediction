# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-516ac1b464ab4de2`

- Quan sát đầu vào: 1598
- Mẫu xe cũ 4–9 chỗ được giữ: 991
- Quan sát bị loại: 607
- Nhóm tin riêng biệt: 991

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 195 |
| not_used | 327 |
| seats_out_of_scope | 36 |
| seats_unknown | 67 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 72 |
| seats_from_listing_description | 6 |
| seats_from_manufacturer_reference | 17 |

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
| mileage | 0 | 0.0% |
| fuel | 0 | 0.0% |
| transmission | 0 | 0.0% |
| body_type | 57 | 5.8% |
| origin | 0 | 0.0% |
| location | 0 | 0.0% |
| seller_type | 284 | 28.7% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 1 | 0.1% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 301 | 30.4% |
| trim | 273 | 27.5% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 719 |
| chotot | 272 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 10 |
| BMW | 39 |
| BYD | 2 |
| Bentley | 8 |
| Chery | 1 |
| Chevrolet | 10 |
| Daewoo | 3 |
| Ford | 91 |
| Geely | 1 |
| Hãng khác | 1 |
| Honda | 41 |
| Hyundai | 75 |
| Infiniti | 1 |
| Isuzu | 1 |
| Jaguar | 1 |
| Jeep | 1 |
| Kia | 81 |
| Land Rover | 18 |
| Lexus | 42 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 7 |
| Maserati | 1 |
| Mazda | 54 |
| Mercedes Benz | 140 |
| Mini | 7 |
| Mitsubishi | 46 |
| Nissan | 16 |
| Peugeot | 7 |
| Porsche | 23 |
| Suzuki | 13 |
| Toyota | 184 |
| VinFast | 52 |
| Volkswagen | 7 |
| Volvo | 3 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 1 Series | 1 |
| 2 | 2 |
| 2008 | 2 |
| 3 | 19 |
| 3 Series | 18 |
| 3008 | 4 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 408 | 1 |
| 5 | 3 |
| 5 Series | 4 |
| 6 | 5 |
| 7 Series | 7 |
| A4 | 1 |
| A6 | 1 |
| A7 | 2 |
| AMG GT | 1 |
| Accent | 10 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 4 |
| Avanza Premio | 1 |
| Aveo | 1 |
| BR V | 1 |
| BR-V | 1 |
| BT 50 | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 2 |
| C Class | 5 |
| C class | 25 |
| CR V | 2 |
| CRV | 11 |
| CX 30 | 1 |
| CX 5 | 2 |
| CX 8 | 1 |
| CX-30 | 2 |
| CX3 | 1 |
| CX5 | 14 |
| CX8 | 5 |
| Camry | 24 |
| Captiva | 1 |
| Carens | 2 |
| Carnival | 23 |
| Cayenne | 8 |
| Cerato | 1 |
| City | 7 |
| Civic | 14 |
| Clubman | 1 |
| Colorado | 1 |
| Coolray | 1 |
| Cooper | 6 |
| Corolla Altis | 2 |
| Corolla Cross | 8 |
| Corolla altis | 7 |
| Creta | 8 |
| Cruze | 2 |
| Custin | 5 |
| Defender | 1 |
| Dòng khác | 8 |
| E Class | 6 |
| E class | 15 |
| EQB | 2 |
| EQS | 1 |
| ES | 2 |
| EcoSport | 11 |
| Elantra | 7 |
| Escape | 1 |
| Everest | 21 |
| Explorer | 5 |
| F0 | 1 |
| Fadil | 10 |
| Fiesta | 1 |
| Flying Spur | 3 |
| Focus | 3 |
| Fortuner | 28 |
| Freelander | 1 |
| Fronx | 1 |
| G class | 4 |
| G50 | 2 |
| GL | 3 |
| GLC | 34 |
| GLC Class | 2 |
| GLE Class | 4 |
| GLK Class | 2 |
| GLS | 7 |
| GLS Class | 1 |
| GX | 6 |
| Grand Starex | 1 |
| Grand livina | 1 |
| Grand vitara | 1 |
| Grandis | 3 |
| Han | 1 |
| Highlander | 1 |
| Hilux | 4 |
| IS | 2 |
| Innova | 38 |
| Innova Cross | 1 |
| Jazz | 3 |
| Jimny | 1 |
| Jolie | 1 |
| K3 | 2 |
| K5 | 2 |
| Khác | 1 |
| Kicks | 1 |
| Kona | 1 |
| LM | 1 |
| LX | 19 |
| Lacetti | 1 |
| Land Cruiser | 16 |
| Levante | 1 |
| Lux A 2.0 | 6 |
| Lux SA 2.0 | 2 |
| M Class | 1 |
| MG5 | 1 |
| ML Class | 1 |
| MU-X | 1 |
| Macan | 14 |
| Matiz | 2 |
| Maybach | 1 |
| Mirage | 1 |
| Morning | 12 |
| Mulsanne | 3 |
| NX | 1 |
| Navara | 3 |
| Navigator | 1 |
| Optima | 1 |
| Outlander | 4 |
| Outlander Sport | 1 |
| Pajero Sport | 4 |
| Panamera | 1 |
| Prado | 7 |
| President | 1 |
| Q2 | 1 |
| Q3 | 1 |
| Q5 | 1 |
| Q7 | 1 |
| Q8 | 1 |
| QX80 | 1 |
| Qashqai | 1 |
| RX | 11 |
| Raize | 4 |
| Range Rover | 11 |
| Range Rover Sport | 3 |
| Range Rover Velar | 2 |
| Ranger | 44 |
| Rondo | 1 |
| Rush | 1 |
| S class | 17 |
| Santa Fe | 6 |
| SantaFe | 17 |
| Sedona | 9 |
| Seltos | 5 |
| Soluto | 1 |
| Sonet | 7 |
| Sorento | 6 |
| Spark | 4 |
| Spectra | 1 |
| Sportage | 7 |
| Sprinter | 1 |
| Starex | 1 |
| Stargazer | 2 |
| Swift | 5 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 3 |
| Terra | 4 |
| Territory | 1 |
| Tourneo | 2 |
| Transit | 1 |
| Triton | 4 |
| Tucson | 10 |
| V Class | 1 |
| V class | 3 |
| VF3 | 10 |
| VF5 | 5 |
| VF5 Plus | 2 |
| VF6 | 4 |
| VF7 | 1 |
| VF8 | 7 |
| VFe34 | 1 |
| Veloz | 5 |
| Veloz Cross | 4 |
| Venza | 2 |
| Verna | 1 |
| Viloran | 4 |
| Vios | 15 |
| Vito | 3 |
| Wigo | 4 |
| Wrangler | 1 |
| X trail | 2 |
| X3 | 2 |
| X4 | 1 |
| X5 | 2 |
| X6 | 2 |
| XC60 | 2 |
| XC90 | 1 |
| XJ series | 1 |
| XL 7 | 2 |
| XL7 | 3 |
| Xforce | 4 |
| Xpander | 19 |
| Yaris | 6 |
| Yaris Cross | 3 |
| ZS | 1 |
| Zinger | 1 |
| i10 | 5 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1989 | 1 |
| 1990 | 1 |
| 1995 | 1 |
| 1999 | 1 |
| 2001 | 2 |
| 2002 | 1 |
| 2003 | 1 |
| 2004 | 3 |
| 2005 | 3 |
| 2006 | 2 |
| 2007 | 5 |
| 2008 | 8 |
| 2009 | 21 |
| 2010 | 17 |
| 2011 | 21 |
| 2012 | 12 |
| 2013 | 11 |
| 2014 | 30 |
| 2015 | 38 |
| 2016 | 58 |
| 2017 | 45 |
| 2018 | 65 |
| 2019 | 82 |
| 2020 | 60 |
| 2021 | 90 |
| 2022 | 119 |
| 2023 | 95 |
| 2024 | 98 |
| 2025 | 86 |
| 2026 | 14 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 6 |
| Bà Rịa - Vũng Tàu | 4 |
| Bình Dương | 24 |
| Bình Phước | 1 |
| Bình Thuận | 1 |
| Bắc Giang | 2 |
| Bắc Ninh | 5 |
| Bến Tre | 1 |
| Cần Thơ | 8 |
| Gia Lai | 3 |
| Hà Nội | 452 |
| Hà Tĩnh | 1 |
| Hưng Yên | 2 |
| Hải Dương | 1 |
| Hải Phòng | 9 |
| Khánh Hòa | 2 |
| Long An | 2 |
| Lào Cai | 1 |
| Lâm Đồng | 8 |
| Lạng Sơn | 1 |
| Nam Định | 2 |
| Nghệ An | 2 |
| Ninh Bình | 1 |
| Phú Yên | 1 |
| Quảng Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 3 |
| TP Hồ Chí Minh | 402 |
| Thanh Hóa | 5 |
| Thái Bình | 2 |
| Tiền Giang | 3 |
| Vĩnh Long | 1 |
| Đà Nẵng | 9 |
| Đăk Lăk | 4 |
| Đắk Lắk | 10 |
| Đồng Nai | 9 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 44 |
| convertible/cabriolet | 2 |
| coupe | 2 |
| crossover | 51 |
| hatchback | 66 |
| kiểu dáng khác | 1 |
| minivan (mpv) | 40 |
| mui trần | 1 |
| pickup | 14 |
| sedan | 249 |
| suv | 417 |
| unknown | 57 |
| van | 7 |
| van/minivan | 40 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 37 |
| 5 | 629 |
| 6 | 5 |
| 7 | 269 |
| 8 | 51 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 157 |
| electric | 38 |
| gasoline | 770 |
| hybrid | 26 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 707 |
| unknown | 284 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
