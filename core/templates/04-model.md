# 04 · Model — <Feature name>

## 1. Process flows

### 1.1 <Scenario name> (to-be)
```plantuml
@startuml
|Customer|
start
:Open request;
|System|
if (Eligible?) then (yes)
  :Create request;
else (no)
  :Show MSG-01;
  stop
endif
stop
@enduml
```
| Step | Actor | Action | Rules | Notes |
|------|-------|--------|-------|-------|

## 2. State machines

### 2.1 <Entity>
```plantuml
@startuml
[*] --> Draft
Draft --> Submitted : submit
Submitted --> Approved : approve [BR-…]
Submitted --> Rejected : reject
Approved --> [*]
Rejected --> [*]
@enduml
```
| From | To | Trigger | Who | Guard (BR-) |
|------|----|---------|-----|-------------|

## 3. Domain model
```plantuml
@startuml
hide circle
hide methods
class Customer {
  name
}
class Order {
  number
  status
}
class "Order line" as OrderLine {
  quantity
}
Customer "1" -- "0..*" Order : places
Order "1" *-- "1..*" OrderLine : contains
@enduml
```
| Entity | Description | Key attributes | Owner system |
|--------|-------------|----------------|--------------|

## 4. Roles & permissions
| Action \ Role | <Role A> | <Role B> | <Admin> |
|---------------|----------|----------|---------|
| View … | Allow | Own only | Allow |
| Approve … | Deny | Approval needed (> €500) | Allow |

## 5. Feature glossary
| Term | Definition | Synonyms | Don't say |
|------|------------|----------|-----------|

## 6. Questions raised by modelling
- Q-… 
