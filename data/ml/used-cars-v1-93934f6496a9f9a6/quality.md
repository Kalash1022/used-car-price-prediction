# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-93934f6496a9f9a6`

- Quan sát đầu vào: 927
- Mẫu xe cũ 4–9 chỗ được giữ: 647
- Quan sát bị loại: 280
- Nhóm tin riêng biệt: 647

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| duplicate_listing | 32 |
| not_used | 237 |
| seats_out_of_scope | 20 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 50 |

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
| seller_type | 186 | 28.7% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 27 | 4.2% |
| trim | 1 | 0.2% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 647 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Audi | 6 |
| BMW | 28 |
| Bentley | 6 |
| Chevrolet | 4 |
| Ford | 60 |
| Geely | 1 |
| Honda | 25 |
| Hyundai | 51 |
| Kia | 44 |
| Land Rover | 15 |
| Lexus | 32 |
| Lincoln | 1 |
| Lynk & Co | 3 |
| MG | 6 |
| Maserati | 1 |
| Mazda | 36 |
| Mercedes Benz | 109 |
| Mini | 7 |
| Mitsubishi | 27 |
| Nissan | 13 |
| Peugeot | 3 |
| Porsche | 13 |
| Suzuki | 7 |
| Toyota | 106 |
| VinFast | 37 |
| Volkswagen | 4 |
| Volvo | 2 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| 01 | 2 |
| 06 | 1 |
| 2 | 1 |
| 2008 | 1 |
| 3 | 13 |
| 3 Series | 14 |
| 3008 | 2 |
| 4 Runner | 1 |
| 4 Series | 2 |
| 5 | 3 |
| 5 Series | 1 |
| 6 | 3 |
| 7 Series | 6 |
| A7 | 1 |
| AMG GT | 1 |
| Accent | 8 |
| Almera | 1 |
| Alphard | 2 |
| Attrage | 3 |
| Aveo | 1 |
| BR V | 1 |
| BT50 | 1 |
| Bentayga | 2 |
| Brio | 1 |
| C class | 24 |
| CRV | 10 |
| CX 30 | 1 |
| CX3 | 1 |
| CX5 | 12 |
| CX8 | 4 |
| Camry | 13 |
| Carnival | 15 |
| Cayenne | 5 |
| Cerato | 1 |
| City | 3 |
| Civic | 8 |
| Clubman | 1 |
| Colorado | 1 |
| Coolray | 1 |
| Cooper | 6 |
| Corolla Cross | 4 |
| Corolla altis | 7 |
| Creta | 3 |
| Cruze | 2 |
| Custin | 2 |
| Defender | 1 |
| E class | 15 |
| EQB | 2 |
| EQS | 1 |
| ES | 2 |
| EcoSport | 8 |
| Elantra | 6 |
| Everest | 13 |
| Explorer | 4 |
| Fadil | 8 |
| Fiesta | 1 |
| Flying Spur | 2 |
| Focus | 2 |
| Fortuner | 13 |
| G class | 4 |
| G50 | 2 |
| GL | 3 |
| GLC | 29 |
| GLE Class | 4 |
| GLK Class | 1 |
| GLS | 7 |
| GX | 5 |
| Grand livina | 1 |
| Highlander | 1 |
| Hilux | 2 |
| Innova | 18 |
| Jazz | 2 |
| Jimny | 1 |
| K3 | 1 |
| K5 | 1 |
| Khác | 1 |
| LM | 1 |
| LX | 14 |
| Land Cruiser | 14 |
| Levante | 1 |
| Lux A 2.0 | 6 |
| Lux SA 2.0 | 2 |
| ML Class | 1 |
| Macan | 7 |
| Morning | 4 |
| Mulsanne | 2 |
| NX | 1 |
| Navara | 3 |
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
| RX | 9 |
| Raize | 3 |
| Range Rover | 9 |
| Range Rover Sport | 3 |
| Range Rover Velar | 2 |
| Ranger | 30 |
| Rush | 1 |
| S class | 12 |
| SantaFe | 15 |
| Sedona | 4 |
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
| Terra | 3 |
| Tourneo | 2 |
| Triton | 4 |
| Tucson | 9 |
| V class | 3 |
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
| X3 | 2 |
| X5 | 2 |
| X6 | 1 |
| XC60 | 1 |
| XC90 | 1 |
| XL7 | 3 |
| Xforce | 2 |
| Xpander | 10 |
| Yaris | 2 |
| Yaris Cross | 3 |
| ZS | 1 |
| Zinger | 1 |
| i10 | 5 |
| i30 | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 1995 | 1 |
| 2001 | 1 |
| 2004 | 1 |
| 2005 | 1 |
| 2006 | 1 |
| 2007 | 2 |
| 2008 | 3 |
| 2009 | 8 |
| 2010 | 9 |
| 2011 | 14 |
| 2012 | 6 |
| 2013 | 8 |
| 2014 | 16 |
| 2015 | 25 |
| 2016 | 37 |
| 2017 | 28 |
| 2018 | 46 |
| 2019 | 57 |
| 2020 | 39 |
| 2021 | 62 |
| 2022 | 81 |
| 2023 | 63 |
| 2024 | 66 |
| 2025 | 62 |
| 2026 | 10 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| An Giang | 5 |
| Bình Dương | 12 |
| Bình Thuận | 1 |
| Bắc Ninh | 5 |
| Cần Thơ | 2 |
| Gia Lai | 2 |
| Hà Nội | 380 |
| Hưng Yên | 1 |
| Hải Dương | 1 |
| Hải Phòng | 8 |
| Lào Cai | 1 |
| Lâm Đồng | 6 |
| Lạng Sơn | 1 |
| Nam Định | 2 |
| Nghệ An | 1 |
| Ninh Bình | 1 |
| Quảng Bình | 1 |
| Quảng Nam | 2 |
| Quảng Ninh | 2 |
| TP Hồ Chí Minh | 203 |
| Thanh Hóa | 1 |
| Thái Bình | 2 |
| Đà Nẵng | 4 |
| Đăk Lăk | 3 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| bán tải / pickup | 41 |
| convertible/cabriolet | 2 |
| coupe | 2 |
| crossover | 47 |
| hatchback | 44 |
| sedan | 175 |
| suv | 301 |
| van/minivan | 35 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 4 | 24 |
| 5 | 426 |
| 6 | 1 |
| 7 | 163 |
| 8 | 33 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| diesel | 95 |
| electric | 25 |
| gasoline | 504 |
| hybrid | 23 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 461 |
| unknown | 186 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
