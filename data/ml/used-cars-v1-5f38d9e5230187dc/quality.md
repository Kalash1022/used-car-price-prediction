# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-5f38d9e5230187dc`

- Quan sát đầu vào: 120
- Mẫu xe cũ 4–9 chỗ được giữ: 86
- Quan sát bị loại: 34
- Nhóm tin riêng biệt: 86

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| not_used | 31 |
| seats_out_of_scope | 6 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 6 |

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
| seller_type | 30 | 34.9% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 3 | 3.5% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 86 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 1 |
| BMW | 3 |
| Bentley | 1 |
| Ford | 18 |
| Honda | 3 |
| Hyundai | 6 |
| Kia | 7 |
| Mazda | 4 |
| Mercedes Benz | 16 |
| Mini | 1 |
| Mitsubishi | 2 |
| Nissan | 2 |
| Peugeot | 1 |
| Porsche | 1 |
| Suzuki | 3 |
| Toyota | 12 |
| VinFast | 4 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 2 | 1 |
| 3 Series | 3 |
| 3008 | 1 |
| Accent | 2 |
| Almera | 1 |
| BT50 | 1 |
| Bentayga | 1 |
| C class | 3 |
| CRV | 1 |
| CX5 | 2 |
| Camry | 3 |
| Carnival | 3 |
| Civic | 2 |
| Cooper | 1 |
| Custin | 1 |
| E class | 2 |
| EQB | 1 |
| EcoSport | 2 |
| Elantra | 1 |
| Everest | 4 |
| Explorer | 1 |
| Fadil | 1 |
| Fortuner | 1 |
| GLC | 8 |
| Innova | 6 |
| Lux A 2.0 | 1 |
| Macan | 1 |
| Morning | 1 |
| Navara | 1 |
| Outlander Sport | 1 |
| Q2 | 1 |
| Ranger | 10 |
| SantaFe | 2 |
| Seltos | 1 |
| Sonet | 1 |
| Spectra | 1 |
| Swift | 1 |
| Tourneo | 1 |
| Triton | 1 |
| V class | 1 |
| VF7 | 1 |
| VF8 | 1 |
| Vios | 2 |
| Vito | 1 |
| XC60 | 1 |
| XL7 | 2 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2001 | 1 |
| 2004 | 1 |
| 2009 | 2 |
| 2014 | 2 |
| 2015 | 2 |
| 2016 | 6 |
| 2017 | 4 |
| 2018 | 7 |
| 2019 | 5 |
| 2020 | 5 |
| 2021 | 2 |
| 2022 | 9 |
| 2023 | 12 |
| 2024 | 14 |
| 2025 | 12 |
| 2026 | 2 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Hà Nội | 35 |
| Hưng Yên | 1 |
| Hải Phòng | 2 |
| TP Hồ Chí Minh | 44 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 13 |
| crossover | 10 |
| hatchback | 6 |
| sedan | 20 |
| suv | 30 |
| van/minivan | 7 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 5 | 62 |
| 6 | 1 |
| 7 | 16 |
| 8 | 7 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 22 |
| electric | 3 |
| gasoline | 54 |
| hybrid | 7 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 56 |
| unknown | 30 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
