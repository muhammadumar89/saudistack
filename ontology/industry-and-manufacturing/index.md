Canonical: https://saudistack.ai/ontology/industry-and-manufacturing/

Ontology for 

# Industry and Manufacturing 

Plants, factories and chip design on one model, from the failure mode to the tapeout. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 3 reference designs 43 objects modelled 39 typed links between them 22 sources of record read §01 Reference design 

## Reliability Atlas 

Reliability Atlas: A Plant Reliability Assessment Study the Operator Can Audit. 

13 objects · Saudi Arabia · DOI 10.5281/zenodo.23157965 Read the full design 

site 

### Plant 

Source: The operator's plant register 

- Design capacity (m3/day) 

- Technology (SWRO or sewage treatment) 

- Contract type 

- 25-year contract term 

- Commercial operation date 

- Location 

asset 

### Production train 

Source: Plant historian 

- Train tag 

- Design capacity 

- Running hours 

- Downtime hours to date 

- Sparing configuration In service On planned maintenance Tripped Under repair Spare 

- belongs to → Plant 

- → Equipment 

asset 

### Equipment 

Source: The plant CMMS 

- Equipment tag 

- Sub-system 

- Criticality class 

- Failure history count 

- MTBF 

- Spare held (yes/no) Operating Failed Under maintenance Removed 

- → Work order 

record 

### Failure mode 

Source: The plant failure studies 

- FMEA line 

- Affected equipment 

- Probability of failure 

- Consequence to production 

- Detection method Identified Assessed Mitigated Accepted 

- affects → Equipment 

- hits → Production train 

record 

### Work order 

Source: The plant CMMS 

- WO number 

- Equipment tag 

- Failure cause code 

- Downtime hours 

- Labor hours 

- Completion date Raised In progress Closed Overdue 

- records → Downtime event 

event 

### Downtime event 

Source: Plant historian 

- Start time 

- End time 

- Duration hours 

- Affected train 

- Production lost (m3) 

- Cause 

- stops → Production train 

record 

### Availability prediction 

Source: The study 

- Predicted availability (%) 

- Method 

- Confidence band 

- Target comparison 

- Model version Drafted Reviewed Accepted 

- compares to → Availability target 

measure 

### Availability target 

Source: The contract and study targets 

- Target value (%) 

- Source (contract or study) 

- Applicable system 

- Agreement date 

measure 

### Criticality index 

Source: The study 

- Contribution to unavailability 

- Probability of failure score 

- System criticality score 

- Rank 

- Ranking date 

- → Production train 

document 

### RCA report 

Source: Plant exports and document packs 

- Major event reference 

- Root causes 

- Validation findings 

- Recommendations 

- Revision number Under review Validated Recommendations closed 

- cites → Reliability program 

event 

### Major event 

Source: Plant exports and document packs 

- Event date 

- Description 

- Production impact 

- RCAs raised 

- Status Open Under investigation Closed 

- stops → Production train 

- raises → RCA report 

material 

### Spare part 

Source: The plant CMMS 

- Part number 

- Covered equipment 

- Stock level 

- Lead time 

- Criticality class In stock Reserved On order Out of stock 

- covers → Equipment 

- ranks by → Criticality index 

document 

### Reliability program 

Source: Plant exports and document packs 

- Program type (RCM/RBI/RIS/RCA) 

- Applicable systems 

- Assessment findings 

- Maturity rating 

- Recommendations Not adopted Assessed Recommended Implemented §02 Reference design 

## Factory Fire Watch 

Factory Fire Watch: Read-Only Smart Fire Protection Monitoring for Every High-Risk Factory. 

14 objects · Saudi Arabia · DOI 10.5281/zenodo.23126565 Read the full design 

site 

### High-risk factory 

Source: The operator's factory register 

- Industrial city 

- Risk classification 

- Assigned LoRaWAN gateways 

- Monitored point count 

- hosts → Fire alarm control panel 

asset 

### Fire alarm control panel 

Source: The factory's fire alarm control panel 

- Make and model (mixed brand, per site survey) 

- Interface type (relay, RS-485, addressable) 

- Zone count 

- General alarm status 

- Fault and disabled states Normal Alarm Fault Disabled 

- → Safety-critical alert 

asset 

### Fire pump 

Source: The pump controller 

- Pump role (main, jockey, diesel) 

- Controller type 

- Run status 

- Fail-to-start signal 

- Power availability Stopped Running Fault Fail to start 

- supplies → Fire water tank 

asset 

### Fire water tank 

Source: Site survey 

- Serving fire suppression reserve 

- Capacity 

- Measured level 

- Configurable alert thresholds 

- Obstruction flag Normal Low level High level Obstruction Sensor fault 

- instruments → Tank level transmitter 

asset 

### Tank level transmitter 

Source: The operator's IoT platform 

- Measurement technology 

- Installation point 

- Last reading 

- Heartbeat and stuck-value state 

- Battery or supply state Healthy Stale reading Offline 

asset 

### Energy meter (CT set) 

Source: The operator's IoT platform 

- CT ratio 

- Per-phase current 

- KWh accumulation 

- Monitored distribution board 

- Supply quality Reporting Stale reading Offline 

asset 

### LoRaWAN gateway 

Source: The operator's IoT platform 

- Placement (RF survey justified) 

- Backhaul technology (4G, microwave, fibre, wired) 

- Signal quality per sensor 

- Firmware version 

- Store-and-forward buffer state Online Degraded Offline 

measure 

### Monitored point 

Source: The operator's IoT platform 

- Point type (water level, energy, pump, FACP) 

- Source device 

- Sampling cadence 

- Alert threshold 

- MQTT topic 

- monitors → High-risk factory 

- feeds → Energy meter (CT set) 

- carries → LoRaWAN gateway 

- triggers → Safety-critical alert 

event 

### Safety-critical alert 

Source: The operator's IoT platform 

- Severity class (safety-critical highest priority) 

- Source monitored point 

- Raised timestamp 

- Acknowledgement and actor 

- Escalation trail Raised Acknowledged Escalated Closed 

- logged in → Audit log record 

record 

### Audit log record 

Source: The operator's IoT platform 

- Safety-critical alert references 

- State transitions 

- Actor and timestamp 

- Configuration changes 

record 

### Periodic monitoring round 

Source: The mobile monitoring tool 

- Factory 

- Checklist items 

- Readings captured 

- Operator 

- Sync state Open Submitted Synced 

- covers → High-risk factory 

record 

### Preventive maintenance visit 

Source: The maintenance schedule 

- Factory and equipment 

- Schedule 

- Corrective response SLA clock 

- Spares consumed 

- Completion evidence Scheduled Completed Overdue 

person 

### Technical personnel 

Source: The operator's staff directory 

- Trained on this system 

- Assigned factories 

- Certification record 

- performs → Preventive maintenance visit 

actor 

### Monitoring officer 

Source: The operator's staff directory 

- Dashboard entitlements 

- Alert acknowledgement authority 

- Escalation list membership 

- acknowledges → Safety-critical alert §03 Reference design 

## Silicon Ledger 

Silicon Ledger: Ontologies for Semiconductor Design From Specification to Tapeout in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.23693146 Read the full design 

document 

### Specification section 

Source: The shared drives for specifications 

- Section number 

- Specification revision 

- Source document and page 

- Owning author 

- Status Draft Released Superseded 

record 

### Requirement 

Source: The requirements site 

- Requirement id 

- Section reference 

- Requirement text 

- owned by → Engineer 

asset 

### Design block 

Source: The version control system 

- Block name 

- RTL file paths 

- Design revision 

- verified by → Verification check 

- implemented by → Engineer 

asset 

### Interface 

Source: The version control system 

- Interface name 

- Signal list 

- Protocol 

- lists → Signal 

asset 

### Signal 

Source: The version control system 

- Signal name 

- Bit width 

- Direction 

- owned by → Interface 

record 

### Design assumption 

Source: Engineer-entered records 

- Assumption text 

- Rationale 

- Source check or waiver 

- covered by → Waiver 

record 

### Verification check 

Source: The version control system 

- Check id 

- Assertion text 

- Tool-neutral form Drafted Awaiting approval Approved In regression Failing Waived 

- proves → Requirement 

record 

### Test 

Source: The version control system 

- Test name 

- Regression suite 

- Last result 

- runs → Verification check 

measure 

### Coverage result 

Source: The simulation and regression environment 

- Metric 

- Value 

- Run id 

- measures → Design block 

record 

### Bug 

Source: The bug records 

- Bug id 

- Severity 

- Affected block 

- affects → Design block 

record 

### Waiver 

Source: Engineer-entered records 

- Waiver id 

- Justification 

- Approver 

- justifies → Requirement 

event 

### Design revision 

Source: The version control system 

- Revision id 

- Date 

- Committed files 

actor 

### Engineer 

- Name 

- Role 

- Owned blocks 

actor 

### Verification lead 

- Approval queue 

- Approval authority 

- Command centre 

record 

### Expert lesson 

Source: A kept record of decisions and outcomes that the next decision reads 

- Lesson text 

- Source check or waiver 

- Project 

- cites → Waiver 

event 

### Foundry handoff 

- Tapeout revision 

- Foundry 

- Delivery date 

- includes → Design block §04 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. The operator's plant register Plant historian The plant CMMS The plant failure studies The study The contract and study targets Plant exports and document packs The operator's factory register The factory's fire alarm control panel The pump controller Site survey The operator's IoT platform The mobile monitoring tool The maintenance schedule The operator's staff directory The shared drives for specifications The requirements site The version control system Engineer-entered records The simulation and regression environment The bug records A kept record of decisions and outcomes that the next decision reads §05 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Mining and Cement → Ontology for 

### Ports and Logistics → Ontology for 

### Rail and Aviation → Ontology for 

### Construction → Ontology for 

### Agriculture and Water → 

Start here 

## Build your industry and manufacturing ontology in house, in the Kingdom. Request a trial See Aineko work
