Canonical: https://saudistack.ai/ontology/mining-and-cement/

Ontology for 

# Mining and Cement 

The haul fleet and the kiln line as living objects, from the payload and the oil sample to the setpoint. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 2 reference designs 32 objects modelled 23 typed links between them 12 sources of record read §01 Reference design 

## Open pit mine haul fleet 

Industrial AI for an Open Pit Mine Haul Fleet in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.23889774 Read the full design 

asset 

### Haul truck 

Source: Fleet management and dispatch system 

- Unit number 

- 100 tonne class 

- New or rebuild cohort 

- Running hours 

- Current haul assignment 

- Availability this month In service Pulled from service In rebuild Standby 

asset 

### Shovel 

Source: Fleet management and dispatch system 

- Unit number 

- 600 tonne class 

- Bucket tooth count 

asset 

### Component 

Source: The maintenance management system 

- Serial number 

- Component type 

- Hours since rebuild 

- installed on → Haul truck 

- hours since → Rebuild 

asset 

### Haul road segment 

Source: The mine plan 

- Segment id 

- Grade 

- Length 

- Ramp flag 

- Source revision 

event 

### Haul cycle 

Source: Fleet management and dispatch system 

- Truck 

- Shovel 

- Dump point 

- Cycle time 

- Delay code 

- occurred during → Shift 

- ran over → Haul road segment 

measure 

### Payload record 

Source: Fleet management and dispatch system 

- Truck 

- Cycle 

- Tonnes 

- belongs to → Haul cycle 

event 

### Telematics alarm 

Source: The original equipment makers' telematics 

- Alarm code 

- Severity 

- Machine 

- Timestamp 

- raised by → Haul truck 

measure 

### Oil sample 

Source: The laboratory 

- Sample date 

- Component 

- Wear metals 

- Viscosity 

- Trend against baseline 

- drawn from → Component 

measure 

### Tyre reading 

Source: Inspection records 

- Truck 

- Position 

- Pressure 

- taken on → Haul truck 

record 

### Work order 

Source: The maintenance management system 

- Work order number 

- Component 

- What failed 

- Work done 

- Planner decision 

- Outcome Drafted by agent Approved In progress Overdue 

- opened on → Component 

event 

### Rebuild 

Source: The maintenance management system 

- Component 

- Rebuild date 

- Hours at rebuild 

- Findings 

- performed on → Component 

asset 

### Ground engaging tool 

Source: Inspection records 

- Tooth position on bucket 

- mounted on → Shovel 

event 

### Shift 

- Crew 

- Start and end 

- Mine superintendent 

- overseen by → Mine superintendent 

actor 

### Maintenance planner 

- Named approver scope 

- Shift 

- works → Shift 

actor 

### Dispatcher 

- Named approver scope 

- Shift 

- Haul redrafts approved 

actor 

### Mine superintendent 

- Command centre owner §02 Reference design 

## Cement kiln control 

A Self-Improving AI System for Cement Kiln Control in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.24048545 Read the full design 

site 

### Kiln line 

Source: The distributed control system and its historian 

- Line number 

- Design tonnes per day of clinker 

- Thermal energy per tonne 

- Stable band definition 

- produces → Clinker sample and quality result 

asset 

### Equipment 

Source: The maintenance management system 

- Equipment tag 

- Kiln position 

- Running hours 

- carries → Tag 

- sits on → Kiln line 

measure 

### Tag 

Source: The distributed control system and its historian 

- Tag name 

- Unit 

- Scan rate 

measure 

### Setpoint 

Source: The distributed control system and its historian 

- Setpoint name 

- Current value 

- Owning controller 

record 

### Recipe 

Source: The distributed control system and its historian 

- Raw mix target 

- Fuel mix ratio 

- specifies → Raw meal lot 

- blends → Fuel lot 

- targets → Clinker sample and quality result 

record 

### Raw meal lot 

Source: The laboratory system for raw meal and clinker quality 

- Lot id 

- Chemistry 

- Feed start 

record 

### Fuel lot 

Source: The fuel and alternative fuel feed records 

- Lot id 

- Calorific value 

- Moisture 

record 

### Clinker sample and quality result 

Source: The laboratory system for raw meal and clinker quality 

- Sample id 

- Sample time 

event 

### Upset 

Source: The object model itself 

- Trigger tags 

- Start 

- End Open Cause drafted Cause confirmed Recovered Closed 

event 

### Operator action 

Source: The shift log 

- Operator 

- Time 

- Setpoints touched 

measure 

### Shell scan 

Source: The kiln shell scanner 

- Scan time 

- Shell temperature profile 

- Hot spot position 

record 

### Work order 

Source: The maintenance management system 

- Work order number 

- Equipment 

- Description 

- covers → Equipment 

record 

### Shift 

Source: The shift log 

- Shift id 

- Crew 

- Start 

actor 

### Control room operator 

- Name 

- Shift 

- Years on the kiln 

- reports to → Shift supervisor 

- works → Shift 

- runs → Kiln line 

actor 

### Shift supervisor 

- Name 

- Shift 

actor 

### Production manager 

- Name 

- Plant §03 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. Fleet management and dispatch system The maintenance management system The mine plan The original equipment makers' telematics The laboratory Inspection records The distributed control system and its historian The laboratory system for raw meal and clinker quality The fuel and alternative fuel feed records The object model itself The shift log The kiln shell scanner §04 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Industry and Manufacturing → Ontology for 

### Ports and Logistics → Ontology for 

### Rail and Aviation → Ontology for 

### Construction → Ontology for 

### Agriculture and Water → 

Start here 

## Build your mining and cement ontology in house, in the Kingdom. Request a trial See Aineko work
