Canonical: https://saudistack.ai/ontology/construction/

Ontology for 

# Construction 

Every pour, crane lift and delivery on one model, with the evidence kept beside each activity. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 1 reference design 15 objects modelled 12 typed links between them 10 sources of record read §01 Reference design 

## Structure Phase Watch 

Structure Phase Watch: Live Production, Crane and Delivery Evidence for Every Pour on a Construction Site. 

15 objects · Saudi Arabia · DOI 10.5281/zenodo.23126448 Read the full design 

asset 

### Tower crane (TC-01 to TC-14) 

Source: Excel lift schedule 

- Crane ID (TC-07) 

- Load and radius from the anti-collision system 

- Wind interlock state 

- Alarm events 

- Shift utilisation Planned lift Lifting Idle waiting for delivery Wind stopped Out of service 

- executes → Lift schedule entry 

asset 

### Crawler crane (6 units) 

Source: Crawler crane telematics 

- Unit serial 

- Running hours 

- Location 

- Lift events Planned lift Operating Idle Under maintenance 

- performs → Lift schedule entry 

asset 

### Casting bed 

Source: Casting bed register and QC release spreadsheet 

- Bed ID 

- Unit type (hollow core, facade panel, stair unit) 

- Cast date 

- Curing state 

- Stripping and QC release dates Casting Curing QC hold QC released Shipped to site 

- casts → Precast unit 

asset 

### Precast unit 

Source: Casting bed register and QC release spreadsheet 

- Unit mark 

- Type 

- Cast date 

- QC hold reason 

- Erecting crane 

- Pour or grid position Cast Curing QC hold QC released On flatbed At laydown Erected 

- erects into → Pour 

asset 

### Flatbed or mixer truck 

Source: Haulage contractor GPS portal 

- Unit number 

- Tracker presence (40 tracked, 20 proposed) 

- Gate in and out times 

- Assigned delivery window 

- Load type At batching plant On haul road Queued at gate At laydown Unloading Returned 

- crosses → Gate movement 

record 

### Batch ticket 

Source: Batch plant SCADA 

- Mix design 

- Batch time 

- Target pour 

- Temperature 

- Quantity 

- targets → Pour 

- → Pour 

record 

### P6 activity (owner baseline or fragnet) 

Source: Primavera P6 

- Activity ID 

- Planned start and finish 

- Float 

- Zone 

- Pour or lift code 

- schedules → Pour 

record 

### Permit to work 

Source: Paper permit to work system 

- Zone 

- Work type 

- Valid from and to 

- Issuing authority 

- Accepting person 

- Declared hazards Issued Suspended Closed Expired 

- covers → Work zone (Zone A to D) 

record 

### Incident or observation form 

Source: Incident and observation forms 

- Zone 

- Type (near miss, observation, incident) 

- Barrier failed 

- Camera clip reference 

- Action raised Reported Under investigation Action open Closed 

- → Work zone (Zone A to D) 

event 

### Gate movement 

Source: Paper gate logs 

- Gate number 

- Timestamp 

- Vehicle 

- Load type 

- Zone called 

event 

### Delivery window 

Source: Primavera P6 

- Zone 

- Requested window 

- Assigned crane 

- Material 

- Clash flag Requested Confirmed Clashed Re-sequenced Completed 

- → Gate movement 

event 

### Lift schedule entry 

Source: Excel lift schedule 

- Crane ID 

- Load 

- Pick location 

- Set location 

- Planned time 

event 

### Pour 

Source: Primavera P6 

- Pour ID 

- Zone 

- Planned date Delayed 

person 

### Worker 

Source: Biometric turnstiles 

- Badge or biometric ID 

- Employer (JV or one of 11 subcontractors) 

- Language tag 

- Gate in and out 

- passes → Gate movement 

site 

### Work zone (Zone A to D) 

Source: Primavera P6 

- Zone code 

- Shade status for the midday ban 

- Camera coverage 

- Active cranes §02 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. Excel lift schedule Crawler crane telematics Casting bed register and QC release spreadsheet Haulage contractor GPS portal Batch plant SCADA Primavera P6 Paper permit to work system Incident and observation forms Paper gate logs Biometric turnstiles §03 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Mining and Cement → Ontology for 

### Industry and Manufacturing → Ontology for 

### Ports and Logistics → Ontology for 

### Rail and Aviation → Ontology for 

### Agriculture and Water → 

Start here 

## Build your construction ontology in house, in the Kingdom. Request a trial See Aineko work
