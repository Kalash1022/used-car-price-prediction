# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-9185d080c06a4cb9`

- Quan sát đầu vào: 638
- Mẫu xe cũ 4–9 chỗ được giữ: 455
- Quan sát bị loại: 183
- Nhóm tin riêng biệt: 455

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 32 |
| not_used | 145 |
| seats_out_of_scope | 12 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 29 |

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
| seller_type | 118 | 25.9% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 20 | 4.4% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 455 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 6 |
| BMW | 17 |
| Bentley | 6 |
| Chevrolet | 2 |
| Ford | 43 |
| Honda | 19 |
| Hyundai | 32 |
| Kia | 35 |
| Land Rover | 9 |
| Lexus | 21 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 2 |
| Maserati | 1 |
| Mazda | 22 |
| Mercedes Benz | 73 |
| Mini | 6 |
| Mitsubishi | 20 |
| Nissan | 10 |
| Peugeot | 3 |
| Porsche | 6 |
| Suzuki | 7 |
| Toyota | 78 |
| VinFast | 28 |
| Volkswagen | 4 |
| Volvo | 1 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 2 | 1 |
| 2008 | 1 |
| 3 | 4 |
| 3 Series | 8 |
| 3008 | 2 |
| 4 Runner | 1 |
| 4 Series | 1 |
| 5 | 1 |
| 5 Series | 1 |
| 6 | 2 |
| 7 Series | 4 |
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
| C class | 17 |
| CRV | 9 |
| CX 30 | 1 |
| CX5 | 10 |
| CX8 | 3 |
| Camry | 12 |
| Carnival | 13 |
| Cayenne | 2 |
| Cerato | 1 |
| City | 1 |
| Civic | 6 |
| Clubman | 1 |
| Colorado | 1 |
| Cooper | 5 |
| Corolla Cross | 3 |
| Corolla altis | 3 |
| Creta | 3 |
| Custin | 2 |
| E class | 8 |
| EQB | 2 |
| EQS | 1 |
| ES | 1 |
| EcoSport | 6 |
| Elantra | 4 |
| Everest | 11 |
| Explorer | 3 |
| Fadil | 4 |
| Flying Spur | 2 |
| Focus | 1 |
| Fortuner | 9 |
| G class | 3 |
| G50 | 1 |
| GL | 2 |
| GLC | 20 |
| GLE Class | 4 |
| GLS | 5 |
| GX | 4 |
| Grand livina | 1 |
| Innova | 16 |
| Jazz | 1 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| LM | 1 |
| LX | 11 |
| Land Cruiser | 10 |
| Levante | 1 |
| Lux A 2.0 | 5 |
| Lux SA 2.0 | 2 |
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
| RX | 4 |
| Raize | 3 |
| Range Rover | 6 |
| Range Rover Sport | 2 |
| Range Rover Velar | 1 |
| Ranger | 20 |
| Rush | 1 |
| S class | 7 |
| SantaFe | 10 |
| Sedona | 1 |
| Seltos | 2 |
| Sonet | 5 |
| Sorento | 3 |
| Spectra | 1 |
| Sportage | 2 |
| Swift | 3 |
| TT | 1 |
| Teana | 2 |
| Teramont X | 3 |
| Terra | 2 |
| Tourneo | 2 |
| Triton | 2 |
| Tucson | 4 |
| V class | 2 |
| VF3 | 4 |
| VF5 | 3 |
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
| 2008 | 2 |
| 2009 | 6 |
| 2010 | 6 |
| 2011 | 8 |
| 2012 | 2 |
| 2013 | 8 |
| 2014 | 10 |
| 2015 | 16 |
| 2016 | 29 |
| 2017 | 21 |
| 2018 | 29 |
| 2019 | 43 |
| 2020 | 28 |
| 2021 | 41 |
| 2022 | 55 |
| 2023 | 48 |
| 2024 | 48 |
| 2025 | 44 |
| 2026 | 6 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 5 |
| Bình Dương | 5 |
| Bình Thuận | 1 |
| Bắc Ninh | 5 |
| Cần Thơ | 2 |
| Hà Nội | 269 |
| Hưng Yên | 1 |
| Hải Phòng | 8 |
| Lào Cai | 1 |
| Lâm Đồng | 4 |
| Nghệ An | 1 |
| Ninh Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 1 |
| TP Hồ Chí Minh | 143 |
| Thái Bình | 2 |
| Đà Nẵng | 2 |
| Đăk Lăk | 2 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 26 |
| convertible/cabriolet | 1 |
| coupe | 1 |
| crossover | 35 |
| hatchback | 32 |
| sedan | 114 |
| suv | 219 |
| van/minivan | 27 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 17 |
| 5 | 285 |
| 6 | 1 |
| 7 | 125 |
| 8 | 27 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 65 |
| electric | 20 |
| gasoline | 354 |
| hybrid | 16 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 337 |
| unknown | 118 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
