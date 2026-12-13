# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-d32964828a363617`

- Quan sát đầu vào: 355
- Mẫu xe cũ 4–9 chỗ được giữ: 266
- Quan sát bị loại: 89
- Nhóm tin riêng biệt: 266

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 7 |
| not_used | 78 |
| seats_out_of_scope | 8 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 19 |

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
| seller_type | 72 | 27.1% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 10 | 3.8% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 266 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 2 |
| BMW | 11 |
| Bentley | 6 |
| Chevrolet | 1 |
| Ford | 36 |
| Honda | 6 |
| Hyundai | 19 |
| Kia | 16 |
| Land Rover | 5 |
| Lexus | 17 |
| Lincoln | 1 |
| Lynk & Co | 2 |
| MG | 1 |
| Mazda | 9 |
| Mercedes Benz | 44 |
| Mini | 4 |
| Mitsubishi | 12 |
| Nissan | 6 |
| Peugeot | 2 |
| Porsche | 4 |
| Suzuki | 5 |
| Toyota | 38 |
| VinFast | 17 |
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
| 5 Series | 1 |
| 7 Series | 4 |
| Accent | 3 |
| Almera | 1 |
| Alphard | 1 |
| Attrage | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| C class | 9 |
| CRV | 2 |
| CX5 | 5 |
| CX8 | 1 |
| Camry | 5 |
| Carnival | 7 |
| Cayenne | 1 |
| Cerato | 1 |
| Civic | 3 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 3 |
| Corolla Cross | 1 |
| Corolla altis | 2 |
| Creta | 1 |
| Custin | 1 |
| E class | 6 |
| EQB | 1 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 4 |
| Elantra | 3 |
| Everest | 9 |
| Explorer | 3 |
| Fadil | 3 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 5 |
| GLC | 13 |
| GLE Class | 3 |
| GLS | 3 |
| GX | 4 |
| Innova | 12 |
| Jazz | 1 |
| Jimny | 1 |
| K3 | 1 |
| LM | 1 |
| LX | 9 |
| Land Cruiser | 4 |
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
| Prado | 1 |
| President | 1 |
| Q2 | 1 |
| Q8 | 1 |
| Qashqai | 1 |
| RX | 2 |
| Raize | 1 |
| Range Rover | 3 |
| Range Rover Sport | 2 |
| Ranger | 17 |
| S class | 4 |
| SantaFe | 7 |
| Seltos | 2 |
| Sonet | 2 |
| Spectra | 1 |
| Sportage | 1 |
| Swift | 1 |
| Teana | 1 |
| Tourneo | 2 |
| Triton | 1 |
| Tucson | 1 |
| V class | 2 |
| VF3 | 1 |
| VF6 | 1 |
| VF7 | 1 |
| VF8 | 5 |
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
| i10 | 2 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2001 | 1 |
| 2004 | 1 |
| 2006 | 1 |
| 2007 | 1 |
| 2008 | 2 |
| 2009 | 2 |
| 2010 | 4 |
| 2011 | 5 |
| 2012 | 1 |
| 2013 | 3 |
| 2014 | 6 |
| 2015 | 5 |
| 2016 | 16 |
| 2017 | 9 |
| 2018 | 19 |
| 2019 | 28 |
| 2020 | 17 |
| 2021 | 24 |
| 2022 | 32 |
| 2023 | 32 |
| 2024 | 29 |
| 2025 | 25 |
| 2026 | 3 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 4 |
| Bình Dương | 4 |
| Bình Thuận | 1 |
| Bắc Ninh | 1 |
| Hà Nội | 139 |
| Hưng Yên | 1 |
| Hải Phòng | 6 |
| Lào Cai | 1 |
| Lâm Đồng | 1 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| TP Hồ Chí Minh | 100 |
| Thái Bình | 1 |
| Đà Nẵng | 2 |
| Đăk Lăk | 2 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 22 |
| convertible/cabriolet | 1 |
| crossover | 21 |
| hatchback | 16 |
| sedan | 67 |
| suv | 122 |
| van/minivan | 17 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 8 |
| 5 | 167 |
| 6 | 1 |
| 7 | 71 |
| 8 | 19 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 46 |
| electric | 10 |
| gasoline | 197 |
| hybrid | 13 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 194 |
| unknown | 72 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
