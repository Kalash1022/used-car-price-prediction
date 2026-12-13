# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-12e09571ff2a2684`

- Quan sát đầu vào: 734
- Mẫu xe cũ 4–9 chỗ được giữ: 513
- Quan sát bị loại: 221
- Nhóm tin riêng biệt: 513

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 32 |
| not_used | 182 |
| seats_out_of_scope | 14 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 35 |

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
| seller_type | 141 | 27.5% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 24 | 4.7% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 513 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 6 |
| BMW | 23 |
| Bentley | 6 |
| Chevrolet | 4 |
| Ford | 44 |
| Honda | 22 |
| Hyundai | 37 |
| Kia | 40 |
| Land Rover | 11 |
| Lexus | 26 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 4 |
| Maserati | 1 |
| Mazda | 25 |
| Mercedes Benz | 86 |
| Mini | 6 |
| Mitsubishi | 20 |
| Nissan | 10 |
| Peugeot | 3 |
| Porsche | 6 |
| Suzuki | 7 |
| Toyota | 85 |
| VinFast | 32 |
| Volkswagen | 4 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 2 | 1 |
| 2008 | 1 |
| 3 | 5 |
| 3 Series | 10 |
| 3008 | 2 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 5 | 2 |
| 5 Series | 1 |
| 6 | 3 |
| 7 Series | 6 |
| A7 | 1 |
| Accent | 4 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 2 |
| Aveo | 1 |
| BR V | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 21 |
| CRV | 9 |
| CX 30 | 1 |
| CX5 | 10 |
| CX8 | 4 |
| Camry | 12 |
| Carnival | 14 |
| Cayenne | 2 |
| Cerato | 1 |
| City | 2 |
| Civic | 7 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 5 |
| Corolla Cross | 4 |
| Corolla altis | 6 |
| Creta | 3 |
| Cruze | 2 |
| Custin | 2 |
| Defender | 1 |
| E class | 9 |
| EQB | 2 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 6 |
| Elantra | 4 |
| Everest | 11 |
| Explorer | 3 |
| Fadil | 6 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 9 |
| G class | 4 |
| G50 | 2 |
| GL | 2 |
| GLC | 22 |
| GLE Class | 4 |
| GLS | 6 |
| GX | 5 |
| Grand livina | 1 |
| Innova | 16 |
| Jazz | 2 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| LM | 1 |
| LX | 14 |
| Land Cruiser | 13 |
| Levante | 1 |
| Lux A 2.0 | 5 |
| Lux SA 2.0 | 2 |
| ML Class | 1 |
| Macan | 3 |
| Morning | 4 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Optima | 1 |
| Outlander | 3 |
| Outlander Sport | 1 |
| Pajero Sport | 2 |
| Panamera | 1 |
| Prado | 4 |
| President | 1 |
| Q2 | 1 |
| Q5 | 1 |
| Q7 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 5 |
| Raize | 3 |
| Range Rover | 6 |
| Range Rover Sport | 2 |
| Range Rover Velar | 2 |
| Ranger | 21 |
| Rush | 1 |
| S class | 10 |
| SantaFe | 11 |
| Sedona | 3 |
| Seltos | 3 |
| Sonet | 5 |
| Sorento | 3 |
| Spectra | 1 |
| Sportage | 3 |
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
| VF5 | 4 |
| VF6 | 2 |
| VF7 | 1 |
| VF8 | 6 |
| Veloz | 2 |
| Venza | 1 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 7 |
| Vito | 2 |
| Wigo | 2 |
| X trail | 1 |
| X3 | 1 |
| X5 | 2 |
| X6 | 1 |
| XC60 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 7 |
| Yaris | 2 |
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
| 2011 | 9 |
| 2012 | 5 |
| 2013 | 8 |
| 2014 | 12 |
| 2015 | 20 |
| 2016 | 31 |
| 2017 | 23 |
| 2018 | 33 |
| 2019 | 46 |
| 2020 | 29 |
| 2021 | 50 |
| 2022 | 60 |
| 2023 | 52 |
| 2024 | 54 |
| 2025 | 53 |
| 2026 | 7 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 5 |
| Bình Dương | 5 |
| Bình Thuận | 1 |
| Bắc Ninh | 5 |
| Cần Thơ | 2 |
| Hà Nội | 309 |
| Hưng Yên | 1 |
| Hải Phòng | 8 |
| Lào Cai | 1 |
| Lâm Đồng | 5 |
| Nghệ An | 1 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 1 |
| TP Hồ Chí Minh | 160 |
| Thái Bình | 2 |
| Đà Nẵng | 2 |
| Đăk Lăk | 2 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 27 |
| convertible/cabriolet | 2 |
| coupe | 1 |
| crossover | 40 |
| hatchback | 36 |
| sedan | 136 |
| suv | 239 |
| van/minivan | 32 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 22 |
| 5 | 324 |
| 6 | 1 |
| 7 | 136 |
| 8 | 30 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 69 |
| electric | 23 |
| gasoline | 405 |
| hybrid | 16 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 372 |
| unknown | 141 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
