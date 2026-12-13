# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-babcd287eed6c509`

- Quan sát đầu vào: 1598
- Mẫu xe cũ 4–9 chỗ được giữ: 730
- Quan sát bị loại: 868
- Nhóm tin riêng biệt: 730

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 195 |
| historical_test_group | 177 |
| not_used | 327 |
| older_vehicle_low_mileage_needs_confirmation | 58 |
| previous_unresolved_duplicate_candidate | 3 |
| seats_out_of_scope | 36 |
| seats_unknown | 67 |
| source_year_2025_but_title_2026 | 1 |
| title_miles_but_mileage_unit_unconfirmed | 5 |
| unknown_model_family | 8 |
| unresolved_duplicate_candidate | 14 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| seats_from_listing_description | 4 |
| seats_from_manufacturer_reference | 14 |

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
| body_type | 50 | 6.8% |
| origin | 0 | 0.0% |
| location | 0 | 0.0% |
| seller_type | 213 | 29.2% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 1 | 0.1% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 258 | 35.3% |
| trim | 235 | 32.2% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 495 |
| chotot | 235 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 8 |
| BMW | 24 |
| BYD | 2 |
| Bentley | 7 |
| Chevrolet | 7 |
| Daewoo | 3 |
| Ford | 64 |
| Geely | 1 |
| Honda | 34 |
| Hyundai | 60 |
| Infiniti | 1 |
| Isuzu | 1 |
| Jaguar | 1 |
| Jeep | 1 |
| Kia | 66 |
| Land Rover | 13 |
| Lexus | 30 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 4 |
| Maserati | 1 |
| Mazda | 31 |
| Mercedes Benz | 95 |
| Mini | 6 |
| Mitsubishi | 38 |
| Nissan | 12 |
| Peugeot | 6 |
| Porsche | 13 |
| Suzuki | 12 |
| Toyota | 139 |
| VinFast | 40 |
| Volkswagen | 5 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 1 Series | 1 |
| 2008 | 1 |
| 3 | 8 |
| 3 Series | 10 |
| 3008 | 4 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 408 | 1 |
| 5 | 1 |
| 5 Series | 3 |
| 6 | 5 |
| 7 Series | 4 |
| A4 | 1 |
| A6 | 1 |
| A7 | 1 |
| AMG GT | 1 |
| Accent | 5 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 3 |
| Avanza Premio | 1 |
| Aveo | 1 |
| BR-V | 1 |
| BT 50 | 1 |
| Bentayga | 2 |
| Brio | 2 |
| C Class | 4 |
| C class | 16 |
| CR V | 2 |
| CRV | 8 |
| CX 30 | 1 |
| CX 5 | 2 |
| CX 8 | 1 |
| CX-30 | 2 |
| CX3 | 1 |
| CX5 | 6 |
| CX8 | 4 |
| Camry | 16 |
| Captiva | 1 |
| Carens | 2 |
| Carnival | 19 |
| Cayenne | 5 |
| City | 6 |
| Civic | 12 |
| Clubman | 1 |
| Colorado | 1 |
| Coolray | 1 |
| Cooper | 5 |
| Corolla Altis | 1 |
| Corolla Cross | 8 |
| Corolla altis | 2 |
| Creta | 8 |
| Cruze | 2 |
| Custin | 5 |
| Defender | 1 |
| E Class | 4 |
| E class | 9 |
| EQB | 1 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 9 |
| Elantra | 5 |
| Escape | 1 |
| Everest | 13 |
| Explorer | 4 |
| F0 | 1 |
| Fadil | 6 |
| Fiesta | 1 |
| Flying Spur | 2 |
| Focus | 2 |
| Fortuner | 21 |
| Freelander | 1 |
| Fronx | 1 |
| G class | 4 |
| G50 | 2 |
| GL | 1 |
| GLC | 24 |
| GLC Class | 1 |
| GLE Class | 3 |
| GLK Class | 1 |
| GLS | 6 |
| GLS Class | 1 |
| GX | 4 |
| Grand Starex | 1 |
| Grand livina | 1 |
| Grand vitara | 1 |
| Grandis | 2 |
| Han | 1 |
| Highlander | 1 |
| Hilux | 2 |
| IS | 2 |
| Innova | 30 |
| Innova Cross | 1 |
| Jazz | 3 |
| Jimny | 1 |
| Jolie | 1 |
| K3 | 2 |
| K5 | 2 |
| Kicks | 1 |
| Kona | 1 |
| LM | 1 |
| LX | 13 |
| Lacetti | 1 |
| Land Cruiser | 13 |
| Levante | 1 |
| Lux A 2.0 | 6 |
| Lux SA 2.0 | 2 |
| M Class | 1 |
| MG5 | 1 |
| ML Class | 1 |
| MU-X | 1 |
| Macan | 8 |
| Matiz | 2 |
| Mirage | 1 |
| Morning | 11 |
| Mulsanne | 3 |
| Navara | 2 |
| Navigator | 1 |
| Optima | 1 |
| Outlander | 4 |
| Outlander Sport | 1 |
| Pajero Sport | 2 |
| Prado | 6 |
| Q3 | 1 |
| Q5 | 1 |
| Q7 | 1 |
| Q8 | 1 |
| QX80 | 1 |
| Qashqai | 1 |
| RX | 9 |
| Raize | 4 |
| Range Rover | 8 |
| Range Rover Sport | 1 |
| Range Rover Velar | 2 |
| Ranger | 30 |
| Rondo | 1 |
| Rush | 1 |
| S class | 13 |
| Santa Fe | 6 |
| SantaFe | 14 |
| Sedona | 8 |
| Seltos | 5 |
| Soluto | 1 |
| Sonet | 4 |
| Sorento | 6 |
| Spark | 2 |
| Sportage | 4 |
| Sprinter | 1 |
| Starex | 1 |
| Stargazer | 2 |
| Swift | 5 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 1 |
| Terra | 3 |
| Territory | 1 |
| Tourneo | 2 |
| Transit | 1 |
| Triton | 3 |
| Tucson | 7 |
| V Class | 1 |
| V class | 1 |
| VF3 | 9 |
| VF5 | 3 |
| VF5 Plus | 2 |
| VF6 | 3 |
| VF7 | 1 |
| VF8 | 7 |
| VFe34 | 1 |
| Veloz | 2 |
| Veloz Cross | 3 |
| Venza | 1 |
| Verna | 1 |
| Viloran | 4 |
| Vios | 11 |
| Wigo | 4 |
| Wrangler | 1 |
| X trail | 1 |
| X3 | 1 |
| X4 | 1 |
| X5 | 1 |
| X6 | 1 |
| XC60 | 1 |
| XJ series | 1 |
| XL 7 | 2 |
| XL7 | 2 |
| Xforce | 3 |
| Xpander | 17 |
| Yaris | 6 |
| Yaris Cross | 2 |
| Zinger | 1 |
| i10 | 3 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1989 | 1 |
| 1995 | 1 |
| 1999 | 1 |
| 2001 | 1 |
| 2003 | 1 |
| 2004 | 2 |
| 2005 | 2 |
| 2006 | 2 |
| 2007 | 4 |
| 2008 | 7 |
| 2009 | 16 |
| 2010 | 15 |
| 2011 | 15 |
| 2012 | 10 |
| 2013 | 8 |
| 2014 | 18 |
| 2015 | 27 |
| 2016 | 39 |
| 2017 | 34 |
| 2018 | 46 |
| 2019 | 62 |
| 2020 | 44 |
| 2021 | 71 |
| 2022 | 85 |
| 2023 | 62 |
| 2024 | 75 |
| 2025 | 72 |
| 2026 | 9 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Bà Rịa - Vũng Tàu | 4 |
| Bình Dương | 20 |
| Bình Phước | 1 |
| Bắc Ninh | 4 |
| Cần Thơ | 7 |
| Gia Lai | 1 |
| Hà Nội | 329 |
| Hà Tĩnh | 1 |
| Hưng Yên | 2 |
| Hải Phòng | 5 |
| Khánh Hòa | 2 |
| Long An | 2 |
| Lâm Đồng | 5 |
| Nam Định | 1 |
| Nghệ An | 1 |
| Phú Yên | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 2 |
| TP Hồ Chí Minh | 304 |
| Thanh Hóa | 3 |
| Thái Bình | 2 |
| Tiền Giang | 1 |
| Vĩnh Long | 1 |
| Đà Nẵng | 6 |
| Đăk Lăk | 2 |
| Đắk Lắk | 9 |
| Đồng Nai | 8 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 26 |
| convertible/cabriolet | 2 |
| coupe | 2 |
| crossover | 33 |
| hatchback | 48 |
| kiểu dáng khác | 1 |
| minivan (mpv) | 38 |
| mui trần | 1 |
| pickup | 12 |
| sedan | 168 |
| suv | 312 |
| unknown | 50 |
| van | 6 |
| van/minivan | 31 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 32 |
| 5 | 444 |
| 6 | 4 |
| 7 | 212 |
| 8 | 38 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 115 |
| electric | 31 |
| gasoline | 563 |
| hybrid | 21 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 517 |
| unknown | 213 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
