# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-d9a04e742f3b0dc5`

- Quan sát đầu vào: 927
- Mẫu xe cũ 4–9 chỗ được giữ: 469
- Quan sát bị loại: 458
- Nhóm tin riêng biệt: 469

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_candidate_linked_to_test | 1 |
| duplicate_listing | 32 |
| historical_test_group | 177 |
| not_used | 237 |
| seats_out_of_scope | 20 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 36 |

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
| seller_type | 132 | 28.1% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 22 | 4.7% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 469 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 5 |
| BMW | 19 |
| Bentley | 6 |
| Chevrolet | 4 |
| Ford | 39 |
| Geely | 1 |
| Honda | 21 |
| Hyundai | 39 |
| Kia | 31 |
| Land Rover | 10 |
| Lexus | 26 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 4 |
| Maserati | 1 |
| Mazda | 16 |
| Mercedes Benz | 81 |
| Mini | 6 |
| Mitsubishi | 21 |
| Nissan | 10 |
| Peugeot | 3 |
| Porsche | 4 |
| Suzuki | 7 |
| Toyota | 77 |
| VinFast | 30 |
| Volkswagen | 2 |
| Volvo | 2 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 2008 | 1 |
| 3 | 3 |
| 3 Series | 9 |
| 3008 | 2 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 5 | 2 |
| 5 Series | 1 |
| 6 | 3 |
| 7 Series | 4 |
| AMG GT | 1 |
| Accent | 4 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 2 |
| Aveo | 1 |
| BR V | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 19 |
| CRV | 8 |
| CX 30 | 1 |
| CX3 | 1 |
| CX5 | 5 |
| CX8 | 3 |
| Camry | 9 |
| Carnival | 11 |
| Cayenne | 2 |
| Cerato | 1 |
| City | 2 |
| Civic | 7 |
| Clubman | 1 |
| Colorado | 1 |
| Coolray | 1 |
| Cooper | 5 |
| Corolla Cross | 4 |
| Corolla altis | 4 |
| Creta | 3 |
| Cruze | 2 |
| Custin | 2 |
| Defender | 1 |
| E class | 9 |
| EQB | 2 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 6 |
| Elantra | 5 |
| Everest | 9 |
| Explorer | 3 |
| Fadil | 6 |
| Fiesta | 1 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 8 |
| G class | 4 |
| G50 | 2 |
| GL | 2 |
| GLC | 20 |
| GLE Class | 3 |
| GLS | 6 |
| GX | 4 |
| Grand livina | 1 |
| Highlander | 1 |
| Innova | 14 |
| Jazz | 2 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| LM | 1 |
| LX | 12 |
| Land Cruiser | 11 |
| Levante | 1 |
| Lux A 2.0 | 6 |
| Lux SA 2.0 | 2 |
| ML Class | 1 |
| Macan | 2 |
| Morning | 4 |
| Mulsanne | 2 |
| NX | 1 |
| Navara | 2 |
| Navigator | 1 |
| Optima | 1 |
| Outlander | 3 |
| Outlander Sport | 1 |
| Pajero Sport | 2 |
| Prado | 4 |
| Q2 | 1 |
| Q5 | 1 |
| Q7 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 7 |
| Raize | 3 |
| Range Rover | 6 |
| Range Rover Sport | 1 |
| Range Rover Velar | 2 |
| Ranger | 17 |
| Rush | 1 |
| S class | 10 |
| SantaFe | 13 |
| Sedona | 3 |
| Seltos | 3 |
| Sonet | 2 |
| Sorento | 3 |
| Sportage | 1 |
| Stargazer | 1 |
| Swift | 3 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 1 |
| Terra | 2 |
| Tourneo | 2 |
| Triton | 3 |
| Tucson | 6 |
| V class | 1 |
| VF3 | 4 |
| VF5 | 3 |
| VF6 | 2 |
| VF7 | 1 |
| VF8 | 6 |
| Veloz | 1 |
| Venza | 1 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 7 |
| Vito | 2 |
| Wigo | 2 |
| X trail | 1 |
| X3 | 1 |
| X5 | 1 |
| X6 | 1 |
| XC60 | 1 |
| XC90 | 1 |
| XL7 | 3 |
| Xforce | 1 |
| Xpander | 8 |
| Yaris | 2 |
| Yaris Cross | 2 |
| Zinger | 1 |
| i10 | 3 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1995 | 1 |
| 2006 | 1 |
| 2007 | 2 |
| 2008 | 2 |
| 2009 | 7 |
| 2010 | 7 |
| 2011 | 9 |
| 2012 | 6 |
| 2013 | 7 |
| 2014 | 8 |
| 2015 | 18 |
| 2016 | 26 |
| 2017 | 20 |
| 2018 | 30 |
| 2019 | 47 |
| 2020 | 26 |
| 2021 | 51 |
| 2022 | 54 |
| 2023 | 41 |
| 2024 | 50 |
| 2025 | 51 |
| 2026 | 5 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Bình Dương | 8 |
| Bình Thuận | 1 |
| Bắc Ninh | 4 |
| Cần Thơ | 2 |
| Hà Nội | 285 |
| Hưng Yên | 1 |
| Hải Phòng | 6 |
| Lào Cai | 1 |
| Lâm Đồng | 4 |
| Nam Định | 1 |
| Nghệ An | 1 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 1 |
| TP Hồ Chí Minh | 141 |
| Thanh Hóa | 1 |
| Thái Bình | 2 |
| Đà Nẵng | 2 |
| Đăk Lăk | 1 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 23 |
| convertible/cabriolet | 2 |
| coupe | 2 |
| crossover | 33 |
| hatchback | 34 |
| sedan | 124 |
| suv | 223 |
| van/minivan | 28 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 20 |
| 5 | 296 |
| 7 | 128 |
| 8 | 25 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 62 |
| electric | 21 |
| gasoline | 368 |
| hybrid | 18 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 337 |
| unknown | 132 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
