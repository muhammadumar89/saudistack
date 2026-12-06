Canonical: https://saudistack.ai/ontology/rail-and-aviation/

Ontology for 

# Rail and Aviation 

Trainsets and aircraft parts traced from the diagnostic event and the scan to the work order. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 2 reference designs 30 objects modelled 24 typed links between them 15 sources of record read §01 Reference design 

## Passenger rail fleet maintenance 

Sovereign AI Reference Architectures for Passenger Rail Fleet Maintenance in Saudi Arabia. 

14 objects · Saudi Arabia · DOI 10.5281/zenodo.24048549 Read the full design 

asset 

### Trainset 

Source: Timetable and train running system 

- Trainset number 

- Diagram 

- Formation 

- Vehicles 

- Morning count status In service In maintenance Stabled Unavailable 

- runs under → Diagram 

asset 

### Vehicle 

Source: Builder's remote monitoring platform 

- Vehicle number 

- Type (locomotive or coach) 

asset 

### Component 

Source: Maintenance management system 

- Serial number 

- Part number 

- Fitted on vehicle 

- fitted on → Vehicle 

- numbered as → Part 

event 

### Diagnostic event 

Source: On board diagnostic logs 

- Builder code 

- Source vocabulary 

- Timestamp 

- raised by → Vehicle 

record 

### Fault 

Source: Maintenance management system 

- Fault code 

- Confirmed cause 

- Confirming engineer 

record 

### Work order 

Source: Depot work orders 

- Work order number 

- Vehicle 

- Depot slot 

- Repeat flag 

- raised against → Vehicle 

material 

### Part 

Source: Spare parts stock system 

- Part number 

- Stock level 

- Depot 

record 

### Depot slot 

Source: Depot work orders 

- Slot id 

- Depot 

- Window 

- reserved for → Vehicle 

- follows → Diagram 

record 

### Diagram 

Source: Timetable and train running system 

- Diagram code 

- Vehicles 

- Journeys 

event 

### Journey 

Source: Timetable and train running system 

- Journey id 

- Trainset 

- Route 

- run by → Trainset 

event 

### Delay 

Source: Timetable and train running system 

- Minutes 

- Cause code 

- Attribution 

- attributed to → Journey 

record 

### Incident 

Source: Passenger incident log 

- Incident id 

- Date 

- Trainset 

- Category 

- recorded on → Trainset 

record 

### Condition case 

Source: Created by the design; the model's own write path 

- Case id 

- Vehicle 

- Triggering events 

- Matched work orders 

- Recommended depot slot 

- Approving engineer Drafted Rejected 

- opened on → Vehicle 

document 

### Agent draft 

Source: Created by the design; the model's own write path 

- Draft type 

- Agent 

- Evidence links 

- Citation set 

- Approval state 

- triggered by → Diagnostic event §02 Reference design 

## Composite part inspection in aviation MRO 

Physical AI System Design for Composite Part Inspection in an Aviation MRO in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.24048561 Read the full design 

actor 

### Customer 

Source: The technical records of each customer's parts 

- Customer code 

- Fleet types 

- Bilateral recognition basis 

- Release certificate format 

- receives → Release 

asset 

### Aircraft 

Source: The maintenance information system (work order header) 

- Registration 

- Manufacturer serial number 

- Operator 

document 

### Part number 

Source: The structural repair manuals under licence 

- Part number 

- Panel type 

- limited by → Allowable limit 

asset 

### Part (serialized) 

Source: The technical records of each customer's parts 

- Serial number 

- Part number 

- Current work order Received In assessment Awaiting scheme approval In repair Final inspection Released Scrapped 

- instantiates → Part number 

record 

### Work order 

Source: The maintenance information system 

- Work order number 

- Task cards 

- Customer 

- opens for → Part (serialized) 

- placed by → Customer 

- breaks into → Task card 

record 

### Task card 

Source: The maintenance information system 

- Card number 

- Task description 

- Technician 

- requires → Technician qualification 

event 

### Inspection 

- Inspection type 

- Inspector 

- Date 

- examines → Part (serialized) 

- belongs to → Work order 

record 

### Scan 

Source: The scan equipment's own computer 

- Scan file reference 

- Method 

- Scanner identity 

event 

### Damage 

- Location on part 

- Extent 

- Depth Drafted Confirmed Amended Rejected 

- located on → Part (serialized) 

- classified as → Damage class 

- evidenced by → Scan 

document 

### Damage class 

Source: The structural repair manuals under licence 

- Class code 

- Definition 

- Standard repair applicability 

document 

### Allowable limit 

Source: The structural repair manuals under licence 

- Limit value 

- Units 

- Part number applicability 

document 

### Repair scheme 

Source: The structural repair manuals under licence 

- Scheme reference 

- Material kit Drafted Approved Superseded 

asset 

### Material lot 

Source: The material and shelf life stock system 

- Lot number 

- Material specification 

- Cure date 

record 

### Technician qualification 

- Technician name 

record 

### Finding 

Source: The quality findings log 

- Finding id 

- Part serial 

- Description 

record 

### Release 

- Release reference 

- Certifying staff 

- Signature method Drafted Signed §03 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. Timetable and train running system Builder's remote monitoring platform Maintenance management system On board diagnostic logs Depot work orders Spare parts stock system Passenger incident log Created by the design; the model's own write path The technical records of each customer's parts The maintenance information system (work order header) The structural repair manuals under licence The maintenance information system The scan equipment's own computer The material and shelf life stock system The quality findings log §04 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Mining and Cement → Ontology for 

### Industry and Manufacturing → Ontology for 

### Ports and Logistics → Ontology for 

### Construction → Ontology for 

### Agriculture and Water → 

Start here 

## Build your rail and aviation ontology in house, in the Kingdom. Request a trial See Aineko work
