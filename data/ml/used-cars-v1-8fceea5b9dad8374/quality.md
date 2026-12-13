# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-8fceea5b9dad8374`

- Quan sát đầu vào: 199
- Mẫu xe cũ 4–9 chỗ được giữ: 150
- Quan sát bị loại: 49
- Nhóm tin riêng biệt: 150

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 7 |
| not_used | 38 |
| seats_out_of_scope | 7 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 11 |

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
| seller_type | 42 | 28.0% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 6 | 4.0% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 150 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 1 |
| BMW | 5 |
| Bentley | 6 |
| Ford | 20 |
| Honda | 3 |
| Hyundai | 9 |
| Kia | 8 |
| Land Rover | 5 |
| Lexus | 8 |
| Lincoln | 1 |
| Mazda | 7 |
| Mercedes Benz | 28 |
| Mini | 3 |
| Mitsubishi | 6 |
| Nissan | 4 |
| Peugeot | 1 |
| Porsche | 2 |
| Suzuki | 4 |
| Toyota | 16 |
| VinFast | 11 |
| Volkswagen | 1 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 2 | 1 |
| 3 | 1 |
| 3 Series | 4 |
| 3008 | 1 |
| 7 Series | 1 |
| Accent | 3 |
| Almera | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| C class | 6 |
| CRV | 1 |
| CX5 | 4 |
| Camry | 3 |
| Carnival | 3 |
| Civic | 2 |
| Clubman | 1 |
| Cooper | 2 |
| Custin | 1 |
| E class | 4 |
| EQB | 1 |
| EcoSport | 2 |
| Elantra | 1 |
| Everest | 5 |
| Explorer | 1 |
| Fadil | 2 |
| Flying Spur | 2 |
| Fortuner | 1 |
| GLC | 11 |
| GLE Class | 2 |
| GLS | 1 |
| GX | 2 |
| Innova | 7 |
| Jimny | 1 |
| LM | 1 |
| LX | 3 |
| Land Cruiser | 1 |
| Lux A 2.0 | 4 |
| Macan | 2 |
| Morning | 1 |
| Mulsanne | 2 |
| Navara | 2 |
| Navigator | 1 |
| Outlander | 2 |
| Outlander Sport | 1 |
| Prado | 1 |
| Q2 | 1 |
| RX | 2 |
| Range Rover | 3 |
| Range Rover Sport | 2 |
| Ranger | 11 |
| SantaFe | 3 |
| Seltos | 1 |
| Sonet | 1 |
| Spectra | 1 |
| Sportage | 1 |
| Swift | 1 |
| Teana | 1 |
| Tourneo | 1 |
| Triton | 1 |
| V class | 1 |
| VF6 | 1 |
| VF7 | 1 |
| VF8 | 3 |
| Viloran | 1 |
| Vios | 2 |
| Vito | 2 |
| Wigo | 1 |
| XC60 | 1 |
| XL7 | 2 |
| Xforce | 2 |
| i10 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2001 | 1 |
| 2004 | 1 |
| 2008 | 1 |
| 2009 | 2 |
| 2010 | 3 |
| 2011 | 3 |
| 2013 | 1 |
| 2014 | 6 |
| 2015 | 4 |
| 2016 | 8 |
| 2017 | 5 |
| 2018 | 9 |
| 2019 | 12 |
| 2020 | 7 |
| 2021 | 16 |
| 2022 | 17 |
| 2023 | 17 |
| 2024 | 19 |
| 2025 | 16 |
| 2026 | 2 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Hà Nội | 72 |
| Hưng Yên | 1 |
| Hải Phòng | 3 |
| Lào Cai | 1 |
| Ninh Bình | 1 |
| TP Hồ Chí Minh | 67 |
| Đăk Lăk | 1 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 15 |
| crossover | 12 |
| hatchback | 11 |
| sedan | 37 |
| suv | 65 |
| van/minivan | 10 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 4 |
| 5 | 104 |
| 6 | 1 |
| 7 | 32 |
| 8 | 9 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 27 |
| electric | 6 |
| gasoline | 106 |
| hybrid | 11 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 108 |
| unknown | 42 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
