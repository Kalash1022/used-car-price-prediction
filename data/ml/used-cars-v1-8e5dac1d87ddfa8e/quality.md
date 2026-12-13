# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-8e5dac1d87ddfa8e`

- Quan sát đầu vào: 275
- Mẫu xe cũ 4–9 chỗ được giữ: 210
- Quan sát bị loại: 65
- Nhóm tin riêng biệt: 210

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 7 |
| not_used | 54 |
| seats_out_of_scope | 8 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 14 |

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
| seller_type | 61 | 29.0% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 7 | 3.3% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 210 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 2 |
| BMW | 8 |
| Bentley | 6 |
| Chevrolet | 1 |
| Ford | 29 |
| Honda | 5 |
| Hyundai | 13 |
| Kia | 11 |
| Land Rover | 5 |
| Lexus | 13 |
| Lincoln | 1 |
| Lynk & Co | 2 |
| MG | 1 |
| Mazda | 9 |
| Mercedes Benz | 35 |
| Mini | 3 |
| Mitsubishi | 9 |
| Nissan | 5 |
| Peugeot | 2 |
| Porsche | 4 |
| Suzuki | 5 |
| Toyota | 26 |
| VinFast | 13 |
| Volkswagen | 1 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 1 |
| 06 | 1 |
| 2 | 1 |
| 3 | 1 |
| 3 Series | 4 |
| 3008 | 2 |
| 4 Series | 1 |
| 5 | 1 |
| 7 Series | 3 |
| Accent | 3 |
| Almera | 1 |
| Alphard | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| C class | 7 |
| CRV | 2 |
| CX5 | 5 |
| CX8 | 1 |
| Camry | 5 |
| Carnival | 5 |
| Cayenne | 1 |
| Civic | 3 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 2 |
| Corolla Cross | 1 |
| Corolla altis | 1 |
| Custin | 1 |
| E class | 5 |
| EQB | 1 |
| ES | 1 |
| EcoSport | 3 |
| Elantra | 1 |
| Everest | 7 |
| Explorer | 2 |
| Fadil | 3 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 2 |
| GLC | 13 |
| GLE Class | 2 |
| GLS | 2 |
| GX | 2 |
| Innova | 9 |
| Jimny | 1 |
| K3 | 1 |
| LM | 1 |
| LX | 7 |
| Land Cruiser | 2 |
| Lux A 2.0 | 4 |
| Macan | 3 |
| Morning | 1 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Outlander | 2 |
| Outlander Sport | 1 |
| Prado | 1 |
| Q2 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 2 |
| Range Rover | 3 |
| Range Rover Sport | 2 |
| Ranger | 14 |
| S class | 2 |
| SantaFe | 5 |
| Seltos | 1 |
| Sonet | 1 |
| Spectra | 1 |
| Sportage | 1 |
| Swift | 1 |
| Teana | 1 |
| Tourneo | 2 |
| Triton | 1 |
| V class | 1 |
| VF6 | 1 |
| VF7 | 1 |
| VF8 | 4 |
| Verna | 1 |
| Viloran | 1 |
| Vios | 3 |
| Vito | 2 |
| Wigo | 1 |
| XC60 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 3 |
| i10 | 2 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2001 | 1 |
| 2004 | 1 |
| 2007 | 1 |
| 2008 | 2 |
| 2009 | 2 |
| 2010 | 4 |
| 2011 | 5 |
| 2013 | 2 |
| 2014 | 6 |
| 2015 | 5 |
| 2016 | 12 |
| 2017 | 7 |
| 2018 | 14 |
| 2019 | 18 |
| 2020 | 9 |
| 2021 | 23 |
| 2022 | 28 |
| 2023 | 25 |
| 2024 | 21 |
| 2025 | 21 |
| 2026 | 3 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Bắc Ninh | 1 |
| Hà Nội | 111 |
| Hưng Yên | 1 |
| Hải Phòng | 3 |
| Lào Cai | 1 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| TP Hồ Chí Minh | 82 |
| Thái Bình | 1 |
| Đà Nẵng | 2 |
| Đăk Lăk | 1 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 19 |
| convertible/cabriolet | 1 |
| crossover | 15 |
| hatchback | 13 |
| sedan | 53 |
| suv | 95 |
| van/minivan | 14 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 6 |
| 5 | 139 |
| 6 | 1 |
| 7 | 51 |
| 8 | 13 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 36 |
| electric | 7 |
| gasoline | 154 |
| hybrid | 13 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 149 |
| unknown | 61 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
