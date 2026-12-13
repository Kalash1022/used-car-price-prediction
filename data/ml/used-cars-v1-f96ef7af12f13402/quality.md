# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-f96ef7af12f13402`

- Quan sát đầu vào: 830
- Mẫu xe cũ 4–9 chỗ được giữ: 582
- Quan sát bị loại: 248
- Nhóm tin riêng biệt: 582

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 32 |
| not_used | 209 |
| seats_out_of_scope | 15 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 42 |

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
| body_type | 0 | 0.0% |
| origin | 0 | 0.0% |
| location | 0 | 0.0% |
| seller_type | 163 | 28.0% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 26 | 4.5% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 582 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 6 |
| BMW | 25 |
| Bentley | 6 |
| Chevrolet | 4 |
| Ford | 50 |
| Honda | 23 |
| Hyundai | 41 |
| Kia | 41 |
| Land Rover | 15 |
| Lexus | 29 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 6 |
| Maserati | 1 |
| Mazda | 31 |
| Mercedes Benz | 100 |
| Mini | 7 |
| Mitsubishi | 22 |
| Nissan | 11 |
| Peugeot | 3 |
| Porsche | 13 |
| Suzuki | 7 |
| Toyota | 97 |
| VinFast | 35 |
| Volkswagen | 4 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 2 | 1 |
| 2008 | 1 |
| 3 | 10 |
| 3 Series | 12 |
| 3008 | 2 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 5 | 3 |
| 5 Series | 1 |
| 6 | 3 |
| 7 Series | 6 |
| A7 | 1 |
| Accent | 6 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 3 |
| Aveo | 1 |
| BR V | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 24 |
| CRV | 9 |
| CX 30 | 1 |
| CX5 | 11 |
| CX8 | 4 |
| Camry | 12 |
| Carnival | 14 |
| Cayenne | 5 |
| Cerato | 1 |
| City | 3 |
| Civic | 7 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 6 |
| Corolla Cross | 4 |
| Corolla altis | 6 |
| Creta | 3 |
| Cruze | 2 |
| Custin | 2 |
| Defender | 1 |
| E class | 13 |
| EQB | 2 |
| EQS | 1 |
| ES | 2 |
| EcoSport | 6 |
| Elantra | 4 |
| Everest | 13 |
| Explorer | 4 |
| Fadil | 7 |
| Flying Spur | 2 |
| Focus | 2 |
| Fortuner | 12 |
| G class | 4 |
| G50 | 2 |
| GL | 2 |
| GLC | 26 |
| GLE Class | 4 |
| GLS | 7 |
| GX | 5 |
| Grand livina | 1 |
| Innova | 17 |
| Jazz | 2 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| LM | 1 |
| LX | 14 |
| Land Cruiser | 14 |
| Levante | 1 |
| Lux A 2.0 | 5 |
| Lux SA 2.0 | 2 |
| ML Class | 1 |
| Macan | 7 |
| Morning | 4 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Optima | 1 |
| Outlander | 3 |
| Outlander Sport | 1 |
| Pajero Sport | 3 |
| Panamera | 1 |
| Prado | 5 |
| President | 1 |
| Q2 | 1 |
| Q5 | 1 |
| Q7 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 7 |
| Raize | 3 |
| Range Rover | 9 |
| Range Rover Sport | 3 |
| Range Rover Velar | 2 |
| Ranger | 23 |
| Rush | 1 |
| S class | 12 |
| SantaFe | 13 |
| Sedona | 3 |
| Seltos | 3 |
| Sonet | 5 |
| Sorento | 3 |
| Spectra | 1 |
| Sportage | 4 |
| Stargazer | 1 |
| Swift | 3 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 3 |
| Terra | 2 |
| Tourneo | 2 |
| Triton | 2 |
| Tucson | 7 |
| V class | 2 |
| VF3 | 5 |
| VF5 | 5 |
| VF6 | 3 |
| VF7 | 1 |
| VF8 | 6 |
| Veloz | 4 |
| Venza | 1 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 10 |
| Vito | 2 |
| Wigo | 2 |
| X trail | 2 |
| X3 | 1 |
| X5 | 2 |
| X6 | 1 |
| XC60 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 7 |
| Yaris | 2 |
| Yaris Cross | 1 |
| ZS | 1 |
| Zinger | 1 |
| i10 | 3 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1995 | 1 |
| 2001 | 1 |
| 2004 | 1 |
| 2006 | 1 |
| 2007 | 1 |
| 2008 | 3 |
| 2009 | 7 |
| 2010 | 6 |
| 2011 | 13 |
| 2012 | 5 |
| 2013 | 8 |
| 2014 | 16 |
| 2015 | 24 |
| 2016 | 36 |
| 2017 | 26 |
| 2018 | 38 |
| 2019 | 50 |
| 2020 | 34 |
| 2021 | 54 |
| 2022 | 73 |
| 2023 | 60 |
| 2024 | 60 |
| 2025 | 55 |
| 2026 | 9 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 5 |
| Bình Dương | 6 |
| Bình Thuận | 1 |
| Bắc Ninh | 5 |
| Cần Thơ | 2 |
| Gia Lai | 1 |
| Hà Nội | 345 |
| Hưng Yên | 1 |
| Hải Dương | 1 |
| Hải Phòng | 8 |
| Lào Cai | 1 |
| Lâm Đồng | 5 |
| Nam Định | 1 |
| Nghệ An | 1 |
| Ninh Bình | 1 |
| Quảng Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 2 |
| TP Hồ Chí Minh | 185 |
| Thái Bình | 2 |
| Đà Nẵng | 3 |
| Đăk Lăk | 3 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 29 |
| convertible/cabriolet | 2 |
| coupe | 1 |
| crossover | 43 |
| hatchback | 39 |
| sedan | 161 |
| suv | 275 |
| van/minivan | 32 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 24 |
| 5 | 375 |
| 6 | 1 |
| 7 | 150 |
| 8 | 32 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 77 |
| electric | 25 |
| gasoline | 460 |
| hybrid | 20 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 419 |
| unknown | 163 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
