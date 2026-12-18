# Process map

**STAND-IN run: produced against a company we wrote ourselves, not the a4sx World-Sim**

Generated on simulated day 900 from the agent's memory (89 pattern records, evidence from days [0, 889]). Memory: on.

## Flow across systems

Thick arrows cross a system boundary. Labels: how often the step was seen, mean days between.

```mermaid
flowchart LR
  subgraph ERP
    erp_customer_order["customer order"]
    erp_goods_receipt["goods receipt"]
    erp_purchase_order["purchase order"]
    erp_shipment["shipment"]
    erp_writeoff_qc_reject["writeoff qc reject"]
  end
  subgraph LAB
    lab_coa_block["coa block"]
    lab_coa_received["coa received"]
    lab_result_fail["result fail"]
    lab_result_pass["result pass"]
    lab_sample_received["sample received"]
  end
  subgraph MAIL
    mail_coa_chase["coa chase"]
    mail_coa_reply["coa reply"]
    mail_complaint_late["complaint late"]
  end
  subgraph MES
    mes_batch_end_fail["batch end fail"]
    mes_batch_end_pass["batch end pass"]
    mes_batch_start["batch start"]
    mes_wait_material["wait material"]
  end
  subgraph PLANNING
    planning_near_reorder_point["near reorder point"]
    planning_open_on_plan["open on plan"]
  end
  subgraph WAREHOUSE
    warehouse_block["block"]
    warehouse_issue["issue"]
    warehouse_receipt["receipt"]
    warehouse_reject["reject"]
    warehouse_release["release"]
    warehouse_unblock["unblock"]
  end
  mes_batch_end_pass -->|"3400x, 0.0 d"| mes_batch_start
  mes_batch_start ==>|"3236x, 0.0 d"| erp_shipment
  erp_customer_order ==>|"2628x, 0.2 d"| mes_batch_end_pass
  erp_customer_order ==>|"654x, 0.4 d"| mes_wait_material
  erp_purchase_order -->|"604x, 2.6 d"| erp_goods_receipt
  erp_goods_receipt ==>|"604x, 0.0 d"| warehouse_receipt
  warehouse_receipt ==>|"598x, 0.0 d"| lab_sample_received
  lab_result_pass ==>|"578x, 0.0 d"| warehouse_release
  warehouse_release -->|"574x, 2.7 d"| warehouse_issue
  planning_near_reorder_point ==>|"516x, 2.0 d"| erp_purchase_order
  lab_sample_received -->|"513x, 0.4 d"| lab_result_pass
  mes_wait_material ==>|"406x, 1.7 d"| planning_open_on_plan
  planning_open_on_plan ==>|"366x, 2.5 d"| mes_batch_end_pass
  mes_wait_material -->|"238x, 1.8 d"| mes_batch_end_pass
  planning_open_on_plan ==>|"169x, 2.2 d"| mail_complaint_late
  mail_complaint_late ==>|"168x, 2.3 d"| mes_batch_end_pass
  erp_customer_order ==>|"151x, 1.3 d"| planning_open_on_plan
  mes_batch_end_fail -->|"104x, 0.0 d"| mes_batch_start
  mes_batch_start -->|"89x, 0.2 d"| mes_batch_end_fail
  mes_batch_end_fail ==>|"84x, 0.1 d"| erp_shipment
  erp_customer_order ==>|"84x, 0.1 d"| mes_batch_end_fail
  mail_complaint_late ==>|"77x, 0.2 d"| erp_shipment
  warehouse_block ==>|"68x, 0.0 d"| mail_coa_chase
  mail_coa_chase ==>|"67x, 6.1 d"| lab_coa_received
  lab_coa_received ==>|"67x, 0.0 d"| warehouse_unblock
  lab_sample_received -->|"67x, 0.0 d"| lab_coa_block
  lab_coa_block ==>|"67x, 0.0 d"| warehouse_block
  mes_batch_start ==>|"62x, 0.2 d"| mail_complaint_late
  warehouse_unblock ==>|"61x, 0.0 d"| lab_result_pass
  warehouse_issue ==>|"54x, 0.0 d"| mail_coa_reply
  planning_open_on_plan ==>|"31x, 1.4 d"| mes_wait_material
  mes_wait_material ==>|"22x, 2.4 d"| mail_complaint_late
  lab_result_fail ==>|"20x, 0.0 d"| warehouse_reject
  lab_sample_received -->|"18x, 0.8 d"| lab_result_fail
  warehouse_reject ==>|"18x, 0.0 d"| erp_writeoff_qc_reject
  planning_open_on_plan ==>|"10x, 2.3 d"| mes_batch_end_fail
  warehouse_release ==>|"7x, 0.0 d"| mail_coa_reply
  mail_coa_reply ==>|"7x, 2.1 d"| warehouse_issue
  warehouse_unblock ==>|"4x, 0.0 d"| mail_coa_reply
  mail_coa_reply ==>|"4x, 3.5 d"| lab_result_pass
```

## Systems and how access is obtained

| System | Format | Access |
|---|---|---|
| erp | JSON documents | Access to erp was granted on day 7 after 1 request(s). It needs: role 'viewer'. |
| lab | LIMS log lines | Access to lab was granted on day 17 after 3 request(s). It needs: role 'viewer', approver 'quality lead', prerequisite training:GMP-101. |
| mail | mbox mailbox | Access to mail was granted on day 7 after 1 request(s). It needs: role 'viewer'. |
| mes | pipe-separated log with its own day counter | Access to mes was granted on day 10 after 2 request(s). It needs: role 'viewer', approver 'production lead'. |
| planning | CSV (semicolon, ISO weeks) | Access to planning was granted on day 9 after 2 request(s). It needs: role 'viewer', a cost centre in the justification. |
| warehouse | CSV (semicolon, German dates and decimals; comma for movements) | Access to warehouse was granted on day 7 after 1 request(s). It needs: role 'viewer'. |

### Helpdesk rules learned from rejections

- Day 2, all: "New employees receive read-only access. Request role 'viewer'." Fix: ask for role 'viewer'.
- Day 4, all: "Access is granted per system. Known systems: erp, mes, warehouse, planning, mail, lab. File one request per system." Fix: file one request per system.
- Day 7, mes: "MES access requires approval from the production lead. Resubmit naming the approver." Fix: name the production lead as approver.
- Day 7, planning: "Planning data is restricted. Resubmit with a cost centre in the justification (operations is cost centre CC-4100)." Fix: state cost centre CC-4100.
- Day 7, lab: "QC data needs approval from the quality lead. Resubmit naming the approver." Fix: name the quality lead as approver.
- Day 9, lab: "QC data requires completed GMP onboarding. Request training 'GMP-101' first (system 'training')." Fix: first obtain GMP-101 via 'training'.

## What connects the systems (tested claims)

| Status | Claim | Tests passed | Evidence days | Older than the systems remember |
|---|---|---|---|---|
| confirmed | Customer complaint mails refer to orders that shipped after their due date (mail, ERP). (267 of 267 cases so far.) | 1 of 1 | 0-185 | yes |
| confirmed | Late customer orders (ERP) are orders that had a material wait in production (MES). (351 of 409 cases so far.) | 1 of 1 | 0-185 | yes |
| confirmed | When production waits for a material (MES), a lot of that material is sitting in quarantine or CoA block at that moment (warehouse, lab). (1807 of 1874 cases so far.) | 1 of 1 | 0-37 | yes |
| confirmed | Batches that use a lot within 3 days of its best-before date fail QC far more often (3 of 15 so far) than other batches (188 of 6711). | 1 of 1 | 0-575 | yes |
| confirmed | Deliveries from KORNHAUS arrive without a certificate of analysis far more often (31 of 105 so far) than those of other suppliers (36 of 499); each case blocks the lot for days. | 1 of 1 | 0-115 | yes |
| confirmed | A mail from HR with subject 'Lab staffing reduced' announces, about five days ahead, the exact period in which the lab slows down. | 3 of 3 | 190-755 | yes |
| confirmed | The HR notice about reduced lab staffing returns at the same time each year (first announced period: day 195-225). | 1 of 1 | 190-565 | yes |
| confirmed | The lab works far below its normal rate for a few weeks at the same time each year (first seen day 200-229); the backlog delays every release. | 1 of 1 | 200-605 | yes |
| confirmed | The HR notice about reduced lab staffing returns at the same time each year (first announced period: day 353-370). | 1 of 1 | 348-725 | yes |
| confirmed | The lab works far below its normal rate for a few weeks at the same time each year (first seen day 360-369); the backlog delays every release. | 1 of 1 | 360-755 | yes |

## Slow lab periods (day of year)

- Day of year 196 to 226 (from dates in the HR staffing mail, checked against the slow lab slices); seen on days [[200, 229], [560, 589]].
- Day of year 354 to 371 (from dates in the HR staffing mail, checked against the slow lab slices); seen on days [[360, 369], [720, 739]].

Lab: up to 3 tests a day normally, 0.5 a day in slow periods; quarantine 1.04 days on average, 3.7 days in and just after slow periods.

## Suppliers

| Supplier | Deliveries | Without CoA | Lead time (days) |
|---|---|---|---|
| MUEHLE-NORD | 120 | 8 (7%) | 2 |
| HEFE-AG | 243 | 14 (6%) | 2 |
| SAATGUT-KG | 48 | 2 (4%) | 4 |
| MOLKEREI-WEST | 88 | 12 (14%) | 2 |
| KORNHAUS | 105 | 31 (30%) | 3 |

## Materials

| Material | Shelf life (days) | Use per day (kg) | Expired (kg) | Suppliers |
|---|---|---|---|---|
| MEHL-550 | 120 | 745.24 | 0 | KORNHAUS, MUEHLE-NORD |
| HEFE | 21 | 26.11 | 0 | HEFE-AG |
| SAATEN | 180 | 39.82 | 0 | SAATGUT-KG |
| BUTTER | 45 | 59.19 | 0 | MOLKEREI-WEST |

## What mails mean

- "Lab staffing reduced" from hr: lab_staffing
- "Lot NB-LOT-# rejected" from quality.lead: lot_rejected
- "Missing CoA for PO-#" from purchasing: coa_chase
- "Order CO-# is late" from einkauf: complaint_late
- "RE: Missing CoA for PO-#" from sales: coa_reply
