# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-293c9ecef7348076`

- Quan sát đầu vào: 542
- Mẫu xe cũ 4–9 chỗ được giữ: 383
- Quan sát bị loại: 159
- Nhóm tin riêng biệt: 383

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 32 |
| not_used | 121 |
| seats_out_of_scope | 12 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 26 |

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
| seller_type | 96 | 25.1% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 15 | 3.9% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 383 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 5 |
| BMW | 15 |
| Bentley | 6 |
| Chevrolet | 2 |
| Ford | 41 |
| Honda | 16 |
| Hyundai | 28 |
| Kia | 29 |
| Land Rover | 6 |
| Lexus | 19 |
| Lincoln | 1 |
| Lynk & Co | 2 |
| MG | 2 |
| Maserati | 1 |
| Mazda | 18 |
| Mercedes Benz | 58 |
| Mini | 4 |
| Mitsubishi | 15 |
| Nissan | 9 |
| Peugeot | 3 |
| Porsche | 4 |
| Suzuki | 6 |
| Toyota | 65 |
| VinFast | 25 |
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
| 3 Series | 7 |
| 3008 | 2 |
| 4 Series | 1 |
| 5 | 1 |
| 5 Series | 1 |
| 6 | 2 |
| 7 Series | 4 |
| A7 | 1 |
| Accent | 4 |
| Almera | 1 |
| Alphard | 1 |
| Attrage | 1 |
| Aveo | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 13 |
| CRV | 7 |
| CX 30 | 1 |
| CX5 | 7 |
| CX8 | 3 |
| Camry | 11 |
| Carnival | 11 |
| Cayenne | 1 |
| Cerato | 1 |
| City | 1 |
| Civic | 6 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 3 |
| Corolla Cross | 3 |
| Corolla altis | 3 |
| Creta | 2 |
| Custin | 2 |
| E class | 6 |
| EQB | 1 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 6 |
| Elantra | 4 |
| Everest | 11 |
| Explorer | 3 |
| Fadil | 4 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 6 |
| G class | 1 |
| G50 | 1 |
| GL | 2 |
| GLC | 17 |
| GLE Class | 3 |
| GLS | 4 |
| GX | 4 |
| Innova | 16 |
| Jazz | 1 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| LM | 1 |
| LX | 9 |
| Land Cruiser | 8 |
| Levante | 1 |
| Lux A 2.0 | 5 |
| Lux SA 2.0 | 2 |
| Macan | 3 |
| Morning | 3 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Outlander | 3 |
| Outlander Sport | 1 |
| Pajero Sport | 2 |
| Prado | 3 |
| President | 1 |
| Q2 | 1 |
| Q5 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 4 |
| Raize | 2 |
| Range Rover | 4 |
| Range Rover Sport | 2 |
| Ranger | 18 |
| S class | 6 |
| SantaFe | 9 |
| Sedona | 1 |
| Seltos | 2 |
| Sonet | 4 |
| Sorento | 2 |
| Spectra | 1 |
| Sportage | 2 |
| Swift | 2 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 1 |
| Terra | 2 |
| Tourneo | 2 |
| Triton | 2 |
| Tucson | 3 |
| V class | 2 |
| VF3 | 3 |
| VF5 | 1 |
| VF6 | 2 |
| VF7 | 1 |
| VF8 | 6 |
| Veloz | 2 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 6 |
| Vito | 2 |
| Wigo | 2 |
| X trail | 1 |
| X3 | 1 |
| X5 | 1 |
| XC60 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 4 |
| Yaris | 2 |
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
| 2010 | 6 |
| 2011 | 7 |
| 2012 | 2 |
| 2013 | 7 |
| 2014 | 7 |
| 2015 | 13 |
| 2016 | 25 |
| 2017 | 15 |
| 2018 | 25 |
| 2019 | 37 |
| 2020 | 23 |
| 2021 | 36 |
| 2022 | 47 |
| 2023 | 41 |
| 2024 | 40 |
| 2025 | 37 |
| 2026 | 5 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 5 |
| Bình Dương | 5 |
| Bình Thuận | 1 |
| Bắc Ninh | 3 |
| Cần Thơ | 2 |
| Hà Nội | 222 |
| Hưng Yên | 1 |
| Hải Phòng | 7 |
| Lào Cai | 1 |
| Lâm Đồng | 3 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 1 |
| TP Hồ Chí Minh | 123 |
| Thái Bình | 2 |
| Đà Nẵng | 2 |
| Đăk Lăk | 2 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 24 |
| convertible/cabriolet | 1 |
| coupe | 1 |
| crossover | 32 |
| hatchback | 27 |
| sedan | 99 |
| suv | 175 |
| van/minivan | 24 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 13 |
| 5 | 242 |
| 6 | 1 |
| 7 | 102 |
| 8 | 25 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 57 |
| electric | 15 |
| gasoline | 295 |
| hybrid | 16 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 287 |
| unknown | 96 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
