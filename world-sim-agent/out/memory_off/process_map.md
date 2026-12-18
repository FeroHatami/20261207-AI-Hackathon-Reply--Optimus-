# Process map

**STAND-IN run: produced against a company we wrote ourselves, not the a4sx World-Sim**

Generated on simulated day 900 from the agent's memory (4 pattern records, evidence from days [850, 889]). Memory: OFF.

## Flow across systems

Thick arrows cross a system boundary. Labels: how often the step was seen, mean days between.

```mermaid
flowchart LR
  subgraph ERP
    erp_customer_order["customer order"]
    erp_goods_receipt["goods receipt"]
    erp_purchase_order["purchase order"]
    erp_shipment["shipment"]
  end
  subgraph LAB
    lab_coa_block["coa block"]
    lab_result_pass["result pass"]
    lab_sample_received["sample received"]
  end
  subgraph MAIL
    mail_coa_chase["coa chase"]
    mail_complaint_late["complaint late"]
  end
  subgraph MES
    mes_batch_end_fail["batch end fail"]
    mes_batch_end_pass["batch end pass"]
    mes_batch_start["batch start"]
    mes_wait_material["wait material"]
  end
  subgraph WAREHOUSE
    warehouse_block["block"]
    warehouse_issue["issue"]
    warehouse_receipt["receipt"]
    warehouse_release["release"]
  end
  mes_batch_end_pass -->|"155x, 0.0 d"| mes_batch_start
  mes_batch_start ==>|"148x, 0.1 d"| erp_shipment
  erp_customer_order ==>|"140x, 0.1 d"| mes_batch_end_pass
  erp_customer_order ==>|"33x, 0.5 d"| mes_wait_material
  erp_purchase_order -->|"29x, 2.6 d"| erp_goods_receipt
  erp_goods_receipt ==>|"29x, 0.0 d"| warehouse_receipt
  warehouse_receipt ==>|"29x, 0.0 d"| lab_sample_received
  warehouse_release -->|"27x, 2.8 d"| warehouse_issue
  lab_result_pass ==>|"27x, 0.0 d"| warehouse_release
  lab_sample_received -->|"25x, 0.0 d"| lab_result_pass
  mes_wait_material -->|"14x, 3.4 d"| mes_batch_end_pass
  erp_customer_order ==>|"4x, 0.0 d"| mes_batch_end_fail
  mes_batch_end_fail -->|"4x, 0.0 d"| mes_batch_start
  mes_batch_start ==>|"4x, 0.0 d"| mail_complaint_late
  mail_complaint_late ==>|"4x, 0.0 d"| erp_shipment
  mes_batch_start -->|"3x, 0.0 d"| mes_batch_end_fail
  mes_batch_end_fail ==>|"3x, 0.0 d"| erp_shipment
  lab_sample_received -->|"3x, 0.0 d"| lab_coa_block
  lab_coa_block ==>|"3x, 0.0 d"| warehouse_block
  warehouse_block ==>|"3x, 0.0 d"| mail_coa_chase
```

## Systems and how access is obtained

| System | Format | Access |
|---|---|---|
| erp | JSON documents | not recorded in memory |
| lab | LIMS log lines | not recorded in memory |
| mail | mbox mailbox | not recorded in memory |
| mes | pipe-separated log with its own day counter | not recorded in memory |
| planning | CSV (semicolon, ISO weeks) | not recorded in memory |
| warehouse | CSV (semicolon, German dates and decimals; comma for movements) | not recorded in memory |

### Helpdesk rules learned from rejections

- none in memory

## What connects the systems (tested claims)

| Status | Claim | Tests passed | Evidence days | Older than the systems remember |
|---|---|---|---|---|
| proposed | Customer complaint mails refer to orders that shipped after their due date (mail, ERP). (5 of 5 cases so far.) | 0 of 0 | 850-890 | no |
| proposed | Late customer orders (ERP) are orders that had a material wait in production (MES). (12 of 12 cases so far.) | 0 of 0 | 850-890 | no |
| proposed | When production waits for a material (MES), a lot of that material is sitting in quarantine or CoA block at that moment (warehouse, lab). (68 of 68 cases so far.) | 0 of 0 | 850-890 | no |

## Slow lab periods (day of year)

- none known

Lab: up to 3 tests a day normally, None a day in slow periods; quarantine 0.52 days on average, None days in and just after slow periods.

## Suppliers

| Supplier | Deliveries | Without CoA | Lead time (days) |
|---|---|---|---|
| KORNHAUS | 5 | 3 (60%) | 3 |
| SAATGUT-KG | 2 | 0 (0%) | 4 |
| HEFE-AG | 12 | 0 (0%) | 2 |
| MOLKEREI-WEST | 5 | 0 (0%) | 2 |
| MUEHLE-NORD | 5 | 0 (0%) | 2 |

## Materials

| Material | Shelf life (days) | Use per day (kg) | Expired (kg) | Suppliers |
|---|---|---|---|---|
| MEHL-550 | 60 | 754.75 | 0 | KORNHAUS, MUEHLE-NORD |
| SAATEN | 60 | 38.5 | 0 | SAATGUT-KG |
| HEFE | 60 | 26.9 | 0 | HEFE-AG |
| BUTTER | 43 | 69.0 | 0 | MOLKEREI-WEST |

## What mails mean

- "Lot NB-LOT-# rejected" from quality.lead: lot_rejected
- "Missing CoA for PO-#" from purchasing: coa_chase
- "Order CO-# is late" from einkauf: complaint_late
- "RE: Missing CoA for PO-#" from sales: coa_reply
