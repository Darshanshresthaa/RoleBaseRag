# CROSS-DOCUMENT CONSISTENCY MATRIX
Rows = shared facts (master sheet section). X = the document must state this fact exactly as in the master sheet. (P) = may mention in summary only, no restricted detail.

| Shared fact | 01 Profile | 02 Plans | 03 Facilities | 04 Rules | 05 Booking | 06 Reception | 07 Registration | 08 Maint. | 09 Safety | 10 Finance | 11 Payments | 12 Mgmt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Company name, address, contacts | X | X | X | X | X | X | X | X | X | X | | X |
| Branches and capacity | X | | X | | X | | | X | X | | | X |
| Operating hours | X | X | X | X | X | X | | | | | | |
| Plan prices, registration fee, deposit | P | X | | | | X | X | | | X | X | X |
| Benefits (pages, credit hours, access) | | X | X | | X | X | X | | | | | |
| Meeting room rates and capacity | | | X | | X | X | | | | X | | X |
| Booking rules (max hours, cancel, no-show) | | | X | | X | X | | | | X | | |
| Billing dates, late fee, suspension | | X | | | | X | X | | | X | X | X |
| Payment methods | | X | | | | X | X | | | X | X | |
| Discount rules | | X | | | | | X | | | X | X | |
| Refund approval limits | | | | | | | | | | X | X | |
| Guest/noise/security rules | | | | X | | X | X | | | | | |
| Violation levels | | | | X | | X | X | | | | | |
| Access card rules | | X | X | X | | X | X | X | X | | | |
| Maintenance priorities P1–P4 | | | (P) | | | X | | X | X | | | X |
| Emergency numbers and assembly points | X | | X | X | | X | | | X | | | |
| Org chart, names, approval levels | X | | | | | X | X | X | X | X | | X |
| Member IDs MEM-1001 to MEM-1012 | | | | | (P) | X | X | | | | X | |

## Leakage rules (RBAC)
- PUBLIC docs (01–05): no payment records, no refund approval limits, no maintenance SLAs or internal inspection schedules, no safety-system technical detail, no revenue/occupancy/expenses, no staff salaries, no member personal data.
- RECEPTIONIST docs (06–07): may use member IDs and registration steps; no financial approval limits beyond "refer to Finance"; no management report data.
- FACILITIES docs (08–09): no payment or revenue data.
- FINANCE docs (10–11): no maintenance SLAs, no management strategy.
- ADMIN doc (12): may summarise all.
