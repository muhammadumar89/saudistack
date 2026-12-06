Canonical: https://saudistack.ai/ontology/ports-and-logistics/

Ontology for 

# Ports and Logistics 

Every berth, crane, consignment and robot on one model, from the vessel call to the customs declaration. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 3 reference designs 46 objects modelled 37 typed links between them 23 sources of record read §01 Reference design 

## Port equipment and berth model 

Industrial Ontology Examples: A Port Equipment and Berth Object Model in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.24048525 Read the full design 

site 

### Berth 

Source: Vessel scheduling and berth planning tool 

- Berth ID 

- Quay length 

- Dredged depth 

- Crane split 

- grants → Berth window 

site 

### Quay section 

Source: Civil works and commissioning records 

- Section ID 

- Length 

- Dredged depth 

- carries → Commissioning record 

site 

### Yard block 

Source: Terminal operating system 

- Block ID 

- Slots 

- Occupancy 

asset 

### Ship to shore crane 

Source: Crane and equipment control systems 

- Crane ID 

- commissioned by → Commissioning record 

- raises → Fault 

asset 

### Yard crane 

Source: Crane and equipment control systems 

- Crane ID 

- Block served 

- Stacking height 

- serves → Yard block 

asset 

### Straddle carrier 

Source: Equipment telematics 

- Unit ID 

- Fuel or battery state 

- Utilization 

asset 

### Equipment component 

Source: Maintenance management system 

- Component ID 

event 

### Vessel call 

Source: Terminal operating system 

- IMO number 

- ETA 

- ETD 

- occupies → Berth 

event 

### Berth window 

Source: Port authority vessel traffic and berth window data 

- Window start 

- Window end 

- Granting authority 

event 

### Fault 

Source: Crane and equipment control systems 

- Fault code 

- Raised at 

- Component 

- slows → Vessel call 

event 

### Move 

Source: Terminal operating system 

- Move ID 

- Box 

- From 

- carries → Box 

- uses → Equipment component 

event 

### Incident 

Source: Safety incident register 

- Incident ID 

- Date 

- Location 

- names → Equipment component 

record 

### Work order 

Source: Maintenance management system 

- Work order number 

- Asset 

- Raised by 

- affects → Berth 

- affects → Berth window 

record 

### Commissioning record 

Source: Civil works and commissioning records 

- Record ID 

- Object 

- Builder 

material 

### Box 

Source: Terminal operating system 

- Container number 

- ISO size type 

- Weight 

measure 

### Productivity measure 

Source: Terminal operating system 

- Measure name 

- Value 

- measures → Vessel call §02 Reference design 

## Freight corridor and customs clearance 

Sovereign AI Architecture for a Freight Corridor and Customs Clearance in Saudi Arabia. 

15 objects · Saudi Arabia · DOI 10.5281/zenodo.24048557 Read the full design 

record 

### Consignment 

Source: Container tracking system 

- Consignment id 

- Container number 

- Commodity class 

- Origin seaport 

- Destination dry port 

- Current hand Booked At port Cleared In transit rail At dry port Delivered Exception 

- carries → Container 

asset 

### Container 

Source: Container tracking system 

- Container number 

- ISO code 

- Reefer flag 

record 

### Declaration 

Source: The customs authority's declaration and clearance interfaces 

- Declaration number 

- Container number 

- Lane Filed Queried Held 

- covers → Container 

record 

### Train 

Source: Rail operations and yard management system 

- Train id 

- Corridor 

- Departure slot 

- hauls → Wagon 

- planned by → Corridor planner 

asset 

### Wagon 

Source: Rail operations and yard management system 

- Wagon id 

- Position on train 

- Container slot 

- slots → Container 

record 

### Road leg 

Source: Transport management system 

- Leg id 

- Container number 

- Haulier 

- moves → Container 

- runs under → Haulier 

actor 

### Haulier 

Source: Transport management system 

- Haulier code 

- Contract reference 

- Telematics format 

site 

### Terminal 

Source: Port community system feeds 

- Terminal code 

- Berth 

- Gate events 

site 

### Dry port 

Source: Rail operations and yard management system 

- Yard code 

- Slot count 

- Dwell baseline 

- controlled by → Yard controller 

record 

### Handover slot 

Source: Rail operations and yard management system 

- Slot id 

- Train 

- Terminal 

- books → Train 

event 

### Exception 

Source: Raised by the design's stall detection and connection watch 

- Exception id 

- Type 

- Consignment 

- halts → Consignment 

record 

### Customer case 

Source: Customer service case log 

- Case id 

- Consignment 

- Question 

- concerns → Consignment 

actor 

### Corridor planner 

- Planner id 

- Shift 

- Approval authority 

actor 

### Yard controller 

- Controller id 

- Shift 

- Re booking authority 

actor 

### Service desk agent 

- Desk id 

- Queue §03 Reference design 

## Mobile robot fulfilment centre 

Physical AI System Design for a Mobile Robot Fulfilment Centre in Saudi Arabia. 

15 objects · Saudi Arabia · DOI 10.5281/zenodo.24048579 Read the full design 

site 

### Zone 

Source: Robot fleet orchestration system 

- Zone ID and boundary in the fleet map 

- ISO 3691-4 zone class 

- Maintenance window schedule 

- Camera views covering it 

- Current slow down state 

- Peak wave assignment Normal Slowed Closed Maintenance window open 

- covers → Camera view 

asset 

### Robot 

Source: Robot fleet orchestration system 

- Fleet robot ID 

- Current zone and position 

- Battery state 

- carries → Tote 

- suffers → Stall 

asset 

### Charging bay 

Source: Robot fleet orchestration system 

- Bay ID 

- Queue length 

- Charger state and fault codes 

asset 

### Pick station 

Source: Warehouse management system 

- Station ID 

- Served zone 

- Port cycle time 

- staffed by → Shift 

asset 

### Camera view 

Source: The building's camera recorders 

- Recorder and stream reference 

- View label 

material 

### Tote 

Source: Warehouse management system 

- Tote ID 

- Contents SKU and lot 

- Last known location 

- fulfils → Order wave 

event 

### Order wave 

Source: Warehouse management system 

- Wave ID 

- Release time 

- Order count 

event 

### Shift 

Source: Labour management system 

- Shift ID 

- Start and end 

- Supervisor on duty 

event 

### Incursion 

Source: The design's own detections 

- Zone 

- Entry and exit time 

- Camera evidence frame 

- inside → Zone 

- evidenced by → Camera view 

event 

### Stall 

Source: The design's own detections 

- Lane 

- Robots affected 

- Start and clear time 

- delays → Order wave 

actor 

### Person role 

Source: Labour management system 

- Pseudonymised badge reference 

- Shift assignment 

- Authorised zones 

- works → Shift 

record 

### Near miss 

Source: Incident and near miss log 

- Log reference 

- Linked incursion or stall 

- Reported time 

- references → Stall 

- triggers → Corrective action 

record 

### Corrective action 

Source: Incident and near miss log 

- Action 

- Owner 

- Due date 

record 

### Agent draft 

Source: The design's own approvals service 

- Drafting agent (incursion, stall, shift) 

- Proposed action 

- Approver role 

- Approval state 

- Citations 

- drafted during → Shift 

system 

### Edge unit 

Source: The design's own edge tier 

- Unit ID 

- Camera group served 

- Models loaded and their versions Healthy Degraded 

- serves → Camera view §04 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. Vessel scheduling and berth planning tool Civil works and commissioning records Terminal operating system Crane and equipment control systems Equipment telematics Maintenance management system Port authority vessel traffic and berth window data Safety incident register Container tracking system The customs authority's declaration and clearance interfaces Rail operations and yard management system Transport management system Port community system feeds Raised by the design's stall detection and connection watch Customer service case log Robot fleet orchestration system Warehouse management system The building's camera recorders Labour management system The design's own detections Incident and near miss log The design's own approvals service The design's own edge tier §05 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Mining and Cement → Ontology for 

### Industry and Manufacturing → Ontology for 

### Rail and Aviation → Ontology for 

### Construction → Ontology for 

### Agriculture and Water → 

Start here 

## Build your ports and logistics ontology in house, in the Kingdom. Request a trial See Aineko work
