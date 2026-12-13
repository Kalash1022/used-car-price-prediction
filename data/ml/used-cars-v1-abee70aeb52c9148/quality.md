# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-abee70aeb52c9148`

- Quan sát đầu vào: 446
- Mẫu xe cũ 4–9 chỗ được giữ: 319
- Quan sát bị loại: 127
- Nhóm tin riêng biệt: 319

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 26 |
| not_used | 95 |
| seats_out_of_scope | 10 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 22 |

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
| seller_type | 80 | 25.1% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 13 | 4.1% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 319 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 4 |
| BMW | 12 |
| Bentley | 6 |
| Chevrolet | 2 |
| Ford | 38 |
| Honda | 11 |
| Hyundai | 24 |
| Kia | 22 |
| Land Rover | 6 |
| Lexus | 17 |
| Lincoln | 1 |
| Lynk & Co | 2 |
| MG | 1 |
| Maserati | 1 |
| Mazda | 12 |
| Mercedes Benz | 50 |
| Mini | 4 |
| Mitsubishi | 13 |
| Nissan | 6 |
| Peugeot | 3 |
| Porsche | 4 |
| Suzuki | 6 |
| Toyota | 51 |
| VinFast | 20 |
| Volkswagen | 2 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 1 |
| 06 | 1 |
| 2 | 1 |
| 2008 | 1 |
| 3 | 3 |
| 3 Series | 5 |
| 3008 | 2 |
| 4 Series | 1 |
| 5 | 1 |
| 5 Series | 1 |
| 7 Series | 4 |
| A7 | 1 |
| Accent | 3 |
| Almera | 1 |
| Alphard | 1 |
| Attrage | 1 |
| Aveo | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 10 |
| CRV | 4 |
| CX5 | 5 |
| CX8 | 2 |
| Camry | 8 |
| Carnival | 10 |
| Cayenne | 1 |
| Cerato | 1 |
| Civic | 5 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 3 |
| Corolla Cross | 1 |
| Corolla altis | 3 |
| Creta | 2 |
| Custin | 1 |
| E class | 6 |
| EQB | 1 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 4 |
| Elantra | 3 |
| Everest | 11 |
| Explorer | 3 |
| Fadil | 3 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 5 |
| G class | 1 |
| GL | 1 |
| GLC | 15 |
| GLE Class | 3 |
| GLS | 3 |
| GX | 4 |
| Innova | 14 |
| Jazz | 1 |
| Jimny | 1 |
| K3 | 1 |
| LM | 1 |
| LX | 9 |
| Land Cruiser | 6 |
| Levante | 1 |
| Lux A 2.0 | 4 |
| Lux SA 2.0 | 1 |
| Macan | 3 |
| Morning | 1 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Outlander | 2 |
| Outlander Sport | 1 |
| Pajero Sport | 1 |
| Prado | 3 |
| President | 1 |
| Q2 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 2 |
| Raize | 1 |
| Range Rover | 4 |
| Range Rover Sport | 2 |
| Ranger | 17 |
| S class | 5 |
| SantaFe | 9 |
| Sedona | 1 |
| Seltos | 2 |
| Sonet | 3 |
| Spectra | 1 |
| Sportage | 2 |
| Swift | 2 |
| TT | 1 |
| Teana | 1 |
| Teramont X | 1 |
| Tourneo | 2 |
| Triton | 2 |
| Tucson | 2 |
| V class | 2 |
| VF3 | 3 |
| VF6 | 2 |
| VF7 | 1 |
| VF8 | 5 |
| Veloz | 2 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 5 |
| Vito | 2 |
| Wigo | 1 |
| X trail | 1 |
| X5 | 1 |
| XC60 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 4 |
| Yaris | 1 |
| i10 | 2 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2001 | 1 |
| 2004 | 1 |
| 2006 | 1 |
| 2007 | 1 |
| 2008 | 2 |
| 2009 | 4 |
| 2010 | 4 |
| 2011 | 6 |
| 2012 | 1 |
| 2013 | 6 |
| 2014 | 7 |
| 2015 | 10 |
| 2016 | 19 |
| 2017 | 13 |
| 2018 | 20 |
| 2019 | 30 |
| 2020 | 19 |
| 2021 | 28 |
| 2022 | 37 |
| 2023 | 36 |
| 2024 | 36 |
| 2025 | 32 |
| 2026 | 5 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Bình Dương | 4 |
| Bình Thuận | 1 |
| Bắc Ninh | 1 |
| Cần Thơ | 2 |
| Hà Nội | 176 |
| Hưng Yên | 1 |
| Hải Phòng | 7 |
| Lào Cai | 1 |
| Lâm Đồng | 2 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| TP Hồ Chí Minh | 112 |
| Thái Bình | 1 |
| Đà Nẵng | 2 |
| Đăk Lăk | 2 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 23 |
| convertible/cabriolet | 1 |
| coupe | 1 |
| crossover | 27 |
| hatchback | 22 |
| sedan | 80 |
| suv | 144 |
| van/minivan | 21 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 11 |
| 5 | 198 |
| 6 | 1 |
| 7 | 89 |
| 8 | 20 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 51 |
| electric | 13 |
| gasoline | 239 |
| hybrid | 16 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 239 |
| unknown | 80 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
