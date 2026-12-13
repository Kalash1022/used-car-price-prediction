# Báo cáo chất lượng dữ liệu xe cũ

Dataset: `used-cars-v1-2c8a85d4fedea92d`

- Quan sát đầu vào: 9
- Mẫu xe cũ 4–9 chỗ được giữ: 7
- Quan sát bị loại: 2
- Nhóm tin riêng biệt: 7

## Lý do loại

Một quan sát có thể có nhiều lý do; tổng số lý do có thể lớn hơn số quan sát bị loại.

| Lý do | Số quan sát |
| --- | ---: |
| not_used | 1 |
| seats_out_of_scope | 1 |

## Cờ cần rà soát trên mẫu được giữ

| Cờ | Số mẫu |
| --- | ---: |
| older_vehicle_low_mileage | 1 |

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
| seller_type | 0 | 0.0% |
| posted_at | 0 | 0.0% |
| url | 0 | 0.0% |
| image | 0 | 0.0% |
| crawl_time | 0 | 0.0% |
| condition | 0 | 0.0% |
| seats | 0 | 0.0% |
| engine_capacity_l | 1 | 14.3% |
| trim | 0 | 0.0% |

## Độ phủ: source

| Giá trị | Số mẫu |
| --- | ---: |
| bonbanh | 7 |

## Độ phủ: brand

| Giá trị | Số mẫu |
| --- | ---: |
| Mercedes Benz | 7 |

## Độ phủ: model

| Giá trị | Số mẫu |
| --- | ---: |
| E class | 1 |
| EQB | 1 |
| GLC | 4 |
| Vito | 1 |

## Độ phủ: year

| Giá trị | Số mẫu |
| --- | ---: |
| 2016 | 1 |
| 2023 | 2 |
| 2024 | 2 |
| 2025 | 2 |

## Độ phủ: location

| Giá trị | Số mẫu |
| --- | ---: |
| TP Hồ Chí Minh | 7 |

## Độ phủ: body_type

| Giá trị | Số mẫu |
| --- | ---: |
| sedan | 1 |
| suv | 5 |
| van/minivan | 1 |

## Độ phủ: seats

| Giá trị | Số mẫu |
| --- | ---: |
| 5 | 5 |
| 7 | 1 |
| 8 | 1 |

## Độ phủ: fuel

| Giá trị | Số mẫu |
| --- | ---: |
| electric | 1 |
| gasoline | 3 |
| hybrid | 3 |

## Độ phủ: seller_type

| Giá trị | Số mẫu |
| --- | ---: |
| dealer | 7 |

## Giới hạn

- Dataset preparation only: no model has been trained or evaluated.
- Groups identify source/listing IDs; cross-listing vehicle matching is not implemented.
- Data-quality summaries are not evidence of model accuracy or market coverage.
- Electric engine capacity is not applicable, although its CSV cell is empty.
