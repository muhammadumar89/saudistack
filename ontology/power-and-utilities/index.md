Canonical: https://saudistack.ai/ontology/power-and-utilities/

Ontology for 

# Power and Utilities 

The grid as one model, from the substation and the relay to the event the control room acts on. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 1 reference design 16 objects modelled 13 typed links between them 10 sources of record read §01 Reference design 

## Grid control room 

Sovereign AI Architecture for a Grid Control Room in Saudi Arabia. 

16 objects · Saudi Arabia · DOI 10.5281/zenodo.23889768 Read the full design 

site 

### Substation 

Source: The network (CIM export) 

- Voltage level 

- Bays 

- Air insulated or gas insulated 

- Region 

- Single line diagram reference 

- contains → Busbar 

asset 

### Transmission line 

Source: The network (CIM export) 

- Voltage 

- Conductor type 

- Length in kilometres 

- terminates at → Substation 

asset 

### Busbar 

Source: The network (CIM export) 

- Voltage 

- Bus section 

- Scheme 

- connects → Transformer 

asset 

### Transformer 

Source: The asset and maintenance system 

- MVA rating 

- Vector group 

- Tap changer type 

asset 

### Breaker 

Source: The asset and maintenance system 

- Voltage 

- Interruption medium 

- Operations count 

- switches → Transmission line 

asset 

### Protection relay 

Source: Protection settings databases 

- Relay model 

- Settings revision 

- Firmware version 

- protects → Transmission line 

event 

### Alarm 

Source: SCADA 

- Timestamp 

- Point 

- Priority Raised Acknowledged 

- references → Protection relay 

event 

### Grid event 

Source: EMS 

- Event type 

- Timestamp 

- Affected assets 

- involves → Transmission line 

record 

### Switching program 

Source: The outage management system 

- Sequence steps 

- Apparatus 

- Drafted by agent Drafted Approved 

- executes → Planned outage 

record 

### Planned outage 

Source: The outage management system 

- Window 

- Apparatus 

- Reason 

- schedules → Transmission line 

record 

### Shift log 

Source: Shift records kept by the supervisors 

- Shift 

- Outgoing supervisor 

- Incoming supervisor 

- approved by → Shift supervisor 

document 

### Operating procedure 

Source: The procedures library 

- Procedure number 

- Title 

- governs → Switching program 

measure 

### Weather cell 

Source: Weather services 

- Cell identifier 

- Forecast temperature 

- Wind 

- bears on → Transmission line 

actor 

### Connected customer 

Source: The connection records 

- Connection point 

- supplied through → Busbar 

actor 

### Control engineer 

- Shift 

- Qualifications 

- Confirmations made 

actor 

### Shift supervisor 

- Shift 

- Approvals issued 

- Programs authorised §02 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. The network (CIM export) The asset and maintenance system Protection settings databases SCADA EMS The outage management system Shift records kept by the supervisors The procedures library Weather services The connection records §03 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Mining and Cement → Ontology for 

### Industry and Manufacturing → Ontology for 

### Ports and Logistics → Ontology for 

### Rail and Aviation → Ontology for 

### Construction → Ontology for 

### Agriculture and Water → 

Start here 

## Build your power and utilities ontology in house, in the Kingdom. Request a trial See Aineko work
