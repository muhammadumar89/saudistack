Canonical: https://saudistack.ai/ontology/agriculture-and-water/

Ontology for 

# Agriculture and Water 

Stewardship of water and crops, read from earth observation, with an inspector deciding each case. Request a trial See Aineko work 

Built on open reference designs for industry in Saudi Arabia 

Do not start from an empty page. Start from a published ontology for your industry. 1 reference design 14 objects modelled 14 typed links between them 12 sources of record read §01 Reference design 

## Fodder Watch 

Fodder Watch: Earth Observation That Turns Restricted-Crop Detections Into Enforceable Case Files. 

14 objects · Saudi Arabia · DOI 10.5281/zenodo.23186675 Read the full design 

site 

### Farm holding 

Source: The national agricultural register 

- Register number 

- Region and governorate 

- Farm coordinates 

- Area tier 

- Crop and livestock activities Registered Unregistered Under review 

- belongs to → Farm enterprise / large farmer 

- holds licence → Crop licence (wheat / seasonal fodder) 

- conditions → Agricultural fuel / electricity service condition record 

site 

### Centre pivot / cultivated field 

Source: The operator's geospatial databases 

- Pivot diameter 

- Cultivated area 

- sits within → Farm holding 

actor 

### Farm enterprise / large farmer 

Source: The national agricultural register 

- Register number 

- Tier 

- Region 

record 

### Crop licence (wheat / seasonal fodder) 

Source: The crop license records 

- Licence number 

- Licensed crop and area 

- → Water source (well) use licence 

record 

### Water source (well) use licence 

Source: The crop license records 

- Well coordinates 

- Permitted use 

- serves → Farm holding 

- → Green fodder ban control 

record 

### Green fodder ban control 

Source: The council resolutions behind the restriction 

- Applicable regions 

- Council resolution 

record 

### Agricultural fuel / electricity service condition record 

Source: Fuel supplier and electricity utility coordination 

- Register validity 

- Licence validity 

record 

### Imagery tasking order 

Source: The imagery adapter 

- Region 

- Revisit window 

- Source (archive mirror / vendor tasking) 

- → Satellite image capture 

event 

### Satellite image capture 

Source: The mirrored Sentinel-2, Sentinel-1 and Landsat archive 

- Scene identifier 

- Sensor (Sentinel-2 / Sentinel-1 / Landsat) 

- produces → Processed imagery product 

record 

### Processed imagery product 

Source: The imagery pipeline 

- Product level 

- evidences → Restricted-crop detection flag 

event 

### Restricted-crop detection flag 

Source: The screening service 

- Parcel reference 

- Crop class 

- Probability 

- Observation dates 

- checked against → Crop licence (wheat / seasonal fodder) 

- opens → Violation case file 

record 

### Violation case file 

Source: The enforcement channel 

- Hectares measured 

- Fine basis (SAR 4,000 per hectare per year, doubling on repeat) 

- assigned to → Field inspector 

person 

### Field inspector 

Source: The operator's directory 

- Region 

- Assigned dispatches 

system 

### Restricted-crop classifier 

Source: The model registry 

- Model version 

- Training window and region 

- User's accuracy on the reference sample 

- scores → Restricted-crop detection flag §02 Systems of record 

## It reads the systems you already run. 

The ontology is a projection of your systems of record, never another copy. These are the sources the designs above read from. The ontology your team builds on them is held as code in your own repository, on models hosted in the Kingdom. The national agricultural register The operator's geospatial databases The crop license records The council resolutions behind the restriction Fuel supplier and electricity utility coordination The imagery adapter The mirrored Sentinel-2, Sentinel-1 and Landsat archive The imagery pipeline The screening service The enforcement channel The operator's directory The model registry §03 Other industries 

## An ontology for every industry that builds the Kingdom. Ontology for 

### Power and Utilities → Ontology for 

### Mining and Cement → Ontology for 

### Industry and Manufacturing → Ontology for 

### Ports and Logistics → Ontology for 

### Rail and Aviation → Ontology for 

### Construction → 

Start here 

## Build your agriculture and water ontology in house, in the Kingdom. Request a trial See Aineko work
