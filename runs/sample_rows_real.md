# Ten training rows of each kind (real source data)

Training rows only. Source: the 1mg brand list (CC BY-SA 4.0) and the Jan Aushadhi product list, 16 December 2026.
Check that the answer follows from the prompt alone.

## rx / ambiguous_product (90 rows in the set)

**1.**
```text
LINE: Biocefu 1-1-1 15 din khane ke baad
CANDIDATES:
C1 | Biocefu 500mg Tablet | Valcret Lifesciences Pvt Ltd | Cefuroxime (500mg)
C2 | Pregakon-ME 750mcg/75mg Capsule | Ikon Pharmachem Pvt Ltd | Methylcobalamin (750mcg) + Pregabalin (75mg)
C3 | Biocof New Syrup | Zydus Cadila | Phenylephrine (2.5mg) + Chlorpheniramine Maleate (2mg)
C4 | Biocefu 250mg Tablet | Valcret Lifesciences Pvt Ltd | Cefuroxime (250mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-1-1","days":15}}
```

**2.**
```text
LINE: cepime 1-0-0 30 din tak
CANDIDATES:
C1 | Ceprolyst 60mg Injection | Septalyst Lifesciences Pvt.Ltd. | Cerebroprotein Hydrolysate (60mg)
C2 | Lordy Tablet | Cosmederma Remedies | Loratadine (10mg)
C3 | Cepime 1000mg Injection | Alembic Pharmaceuticals Ltd | Cefepime (1000mg)
C4 | Cepime 250mg Injection | Alembic Pharmaceuticals Ltd | Cefepime (250mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-0","days":30}}
```

**3.**
```text
LINE: OFO 200mg रात को एक 15 दिन
CANDIDATES:
C1 | Ofoxin OZ 200mg/500mg Tablet | Sbp Healthcare Pvt Ltd | Ofloxacin (200mg) + Ornidazole (500mg)
C2 | Oford-LB Tablet | TTK Healthcare Ltd | Ornidazole (500mg) + Ofloxacin (200mg)
C3 | OF OZ 200mg/500mg Tablet | Primus Pharmaceuticals | Ofloxacin (200mg) + Ornidazole (500mg)
C4 | OFO Suspension | Osmed Formulations | Ofloxacin (50mg)
C5 | OFO 200mg Tablet | Nac International | Ofloxacin (200mg)
C6 | Ofo 200mg Tablet | Anglo-French Drugs & Industries Ltd | Ofloxacin (200mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"0-0-1","days":15}}
```

**4.**
```text
LINE: Mcmx bd 7 days
CANDIDATES:
C1 | Mucosyn 500mg/75mg Tablet | Alembic Pharmaceuticals Ltd | Levofloxacin (500mg) + Ambroxol (75mg)
C2 | Mucomix Injection | Samarth Life Sciences Pvt Ltd | Acetylcysteine (200mg/ml)
C3 | Mucomix Tablet | Samarth Life Sciences Pvt Ltd | Acetylcysteine (600mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":7}}
```

**5.**
```text
LINE: Tab stprd din mein 3 baar 15 din tak khane ke baad
CANDIDATES:
C1 | Sitapride 50mg Tablet | Micro Labs Ltd | Sitagliptin (50mg)
C2 | Sitapride 100 Tablet | Micro Labs Ltd | Sitagliptin (100mg)
C3 | Sitapride 25mg Tablet | Micro Labs Ltd | Sitagliptin (25mg)
C4 | Sitazit-M 50mg/500mg Tablet | Glenmark Pharmaceuticals Ltd | Sitagliptin  (50mg) + Metformin (500mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"TDS","days":15}}
```

**6.**
```text
LINE: Inj Tranimik twice a day x 3d
CANDIDATES:
C1 | Tranimik 500mg Injection | Zee Laboratories | Amikacin (500mg)
C2 | Tranimik 250mg Injection | Zee Laboratories | Amikacin (250mg)
C3 | Tranimik 100mg Injection | Zee Laboratories | Amikacin (100mg)
C4 | Tramot Plus 325 mg/37.5 mg Tablet | Bennet Pharmaceuticals Limited | Paracetamol/Acetaminophen  (325mg) + Tramadol (37.5mg)
C5 | Duloxefit 30 Tablet | Positif Life sciences | Duloxetine (30mg)
C6 | Oricort 40mg Injection | Octavius Pharma Pvt Ltd | Triamcinolone (40mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":3}}
```

**7.**
```text
LINE: itaus 1 - 0 - 1 x 5d
CANDIDATES:
C1 | Itrafez 200mg Tablet | Meditia Lab Pvt. Ltd. | Itraconazole (200mg)
C2 | Itraus 100mg Capsule | Aelius Lifesciences Llp | Itraconazole (100mg)
C3 | Itroked 200 Capsule | Kedarnath Healthcare pvt Ltd | Itraconazole (200mg)
C4 | Itraus 200mg Capsule | Aelius Lifesciences Llp | Itraconazole (200mg)
C5 | Itrabust 200 Capsule | Jaiwik Biotech | Itraconazole (200mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-1","days":5}}
```

**8.**
```text
LINE: TAB Scmn सुबह-दोपहर-शाम 10 दिन तक
CANDIDATES:
C1 | Sectocef O Dry Syrup | Ridhima Biocare | Cefixime (50mg) + Ofloxacin (50mg)
C2 | Seclomed Plus 200mg/20mg Capsule | Medmom Pharmaceuticals LLP | Aceclofenac (200mg) + Rabeprazole (20mg)
C3 | Secmin 25mg Tablet | Consern Pharma Limited | Nortriptyline (25mg)
C4 | Sectocef O Kid 100mg/100mg Tablet | Ridhima Biocare | Cefixime (100mg) + Ofloxacin (100mg)
C5 | Secmin 50 Tablet | Consern Pharma Limited | Nortriptyline (50mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-1-1","days":10}}
```

**9.**
```text
LINE: Inj. lpmk din me do baar x 14 din
CANDIDATES:
C1 | Lupiplax Tablet | Lupin Ltd | Bisacodyl (5mg)
C2 | Drawspaz 250mg/80mg Tablet | Welbe Life Sciences | Drotaverine (250mg) + Mefenamic Acid (80mg)
C3 | Lupimox C Capsule | Lupin Ltd | Amoxycillin (250mg) + Cloxacillin (250mg)
C4 | Lupamik 500mg Injection | Lupin Ltd | Amikacin (500mg)
C5 | Lupamik 250mg Injection | Lupin Ltd | Amikacin (250mg)
C6 | Voage M 10mg/1000mg Tablet | Alembic Pharmaceuticals Ltd | Dapagliflozin (10mg) + Metformin (1000mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":14}}
```

**10.**
```text
LINE: TRIHIT ज़रूरत पड़ने पर 30 दिन तक खाली पेट
CANDIDATES:
C1 | Dolnac 50 Injection | Dolphar Life Care Pvt Ltd | Nandrolone Decanoate (50mg)
C2 | Akuminic P Syrup | Akumentis Healthcare Ltd | Chlorpheniramine Maleate (1mg/5ml) + Paracetamol (125mg/5ml)
C3 | Triogliz Tablet | Lia Life Sciences Pvt Ltd | Glimepiride (2mg) + Metformin (500mg)
C4 | Trihit 250mg Injection | Penardo Biotech | Ceftriaxone (250mg)
C5 | Trihit 1000mg Injection | Penardo Biotech | Ceftriaxone (1000mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"SOS","days":30}}
```

## rx / no_candidate_match (244 rows in the set)

**1.**
```text
LINE: Levomed 500mg दिन में दो बार 5 दिन तक
CANDIDATES:
C1 | Levenue 250 Tablet | Alkem Laboratories Ltd | Levetiracetam (250mg)
C2 | Panpace 40mg Injection | Posilive Pharmaceuticals | Pantoprazole (40mg)
C3 | Levoz 5mg Tablet | Ethix Healthcare | Levocetirizine (5mg)
C4 | Semirab 20mg Tablet | Amon Biotech | Rabeprazole (20mg)
C5 | Levolin 1mg Syrup | Cipla Ltd | Levosalbutamol (1mg/5ml)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":5}}
```

**2.**
```text
LINE: quinaprim 15mg 1-0-0 15 दिन तक खाने के बाद
CANDIDATES:
C1 | Neuropentin M 300 mg/500 mcg Capsule | Synokem Pharmaceuticals Ltd | Gabapentin (300mg) + Methylcobalamin (500mcg)
C2 | Quickcin 500mg Tablet | Cure Quick Pharmaceuticals | Cefalexin (500mg)
C3 | Quicef 125mg Syrup | Hind Pharma | Cefalexin (125mg)
C4 | Quietal 200mg Tablet | Consern Pharma Limited | Chlorpromazine (200mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-0","days":15}}
```

**3.**
```text
LINE: Cap EDIRAZ IT three times a day x 10 days
CANDIDATES:
C1 | Telmlet AM 40mg/5mg Tablet | Akshita Remedies | Telmisartan (40mg) + Amlodipine (5mg)
C2 | Ediflox 50mg Suspension | Abron Healthcare | Ofloxacin (50mg)
C3 | Decrol 50mg Injection | Asterisk Laboratories India Pvt Ltd | Nandrolone Decanoate (50mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"TDS","days":10}}
```

**4.**
```text
LINE: moxigram din mein 2 baar x 30 din
CANDIDATES:
C1 | Moxclav 228.5mg Tablet | Sun Pharmaceutical Industries Ltd | Amoxycillin  (200mg) + Clavulanic Acid (28.5mg)
C2 | Moxi CV 625mg Tablet | Msk Healthcare Pvt Ltd | Amoxycillin  (500mg) + Clavulanic Acid (125mg)
C3 | Moxybexin 250mg/8mg Tablet | Arbro Pharmaceuticals Pvt Ltd | Amoxycillin (250mg) + Bromhexine (8mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":30}}
```

**5.**
```text
LINE: Tab OLPIN 5MG zaroorat padne par 30 din tak
CANDIDATES:
C1 | Olpit-OZ 200mg/500mg Tablet | Epitome Life Sciences | Ofloxacin (200mg) + Ornidazole (500mg)
C2 | Olpefast RT 5mg Tablet MD | Fast cure Pharma | Olanzapine (5mg)
C3 | Floxwin 200mg Tablet | Sois Formulations Pvt Ltd | Ofloxacin (200mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"SOS","days":30}}
```

**6.**
```text
LINE: Cap. Reeb IT 20mg/150mg SR 0-0-1 x14d
CANDIDATES:
C1 | Reeborn A Tablet | Johnlee Pharmaceuticals Pvt Ltd | Trypsin (48mg) + Rutoside (100mg)
C2 | Reepag 2mg Tablet | Johnlee Pharmaceuticals Pvt Ltd | Repaglinide (2mg)
C3 | Reepag MF 2mg/500mg Tablet | Johnlee Pharmaceuticals Pvt Ltd | Repaglinide (2mg) + Metformin (500mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"0-0-1","days":14}}
```

**7.**
```text
LINE: Syp. scocuf-a 1 - 0 - 1
CANDIDATES:
C1 | Scodia SR 500 Tablet | Apex Laboratories Pvt Ltd | Metformin (500mg)
C2 | Scoff 50mg Oral Suspension | Iscon Life Sciences | Ofloxacin (50mg/5ml)
C3 | Scot 50mg/325mg Tablet | Blubell Pharma | Diclofenac (50mg) + Paracetamol (325mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-1","days":null}}
```

**8.**
```text
LINE: Susp. PANWRM I ORAL दिन में 2 बार 30 दिन
CANDIDATES:
C1 | Pantabrooks 40mg Injection | Brooks Laboratories Limited | Pantoprazole (40mg)
C2 | Pantomac Tablet | Raffles Pharmaceuticals | Pantoprazole (40mg)
C3 | Cytalon 500 Injection | Celon Laboratories Ltd | Cytarabine (500mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":30}}
```

**9.**
```text
LINE: Inj Demlofen SOS x 5d before food
CANDIDATES:
C1 | Demol P 50mg/325mg Tablet | Dr. Edwin Lab | Diclofenac (50mg) + Paracetamol (325mg)
C2 | Floxicar OZ 200mg/500mg Tablet | Raikar Pharmaceuticals Pvt Ltd | Ofloxacin (200mg) + Ornidazole (500mg)
C3 | Emdar 4mg Tablet MD | Arlak Biotech Pvt Ltd | Ondansetron (4mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"SOS","days":5}}
```

**10.**
```text
LINE: Tab worliv roz ek baar 15 din
CANDIDATES:
C1 | Trilex SL 1000mg/500mg Injection | Lexus Organics | Ceftriaxone (1000mg) + Sulbactam (500mg)
C2 | Alcef 200mg Tablet | Southshourne Corporation India | Cefixime (200mg)
C3 | Amlovaz 5mg Tablet | Edinburgh Pharmaceuticals | Amlodipine (5mg)
C4 | Prealdonil 150mg/75mg Tablet | Zydus Cadila | Epalrestat (150mg) + Pregabalin (75mg)
C5 | Kusamox 500mg/125mg Tablet | Kusum Healthcare Pvt Ltd | Amoxycillin  (500mg) + Clavulanic Acid (125mg)
C6 | Worflox 400mg Tablet | Wockhardt Ltd | Norfloxacin (400mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"OD","days":15}}
```

## rx / not_a_medicine (97 rows in the set)

**1.**
```text
LINE: 5 din baad dikhayein
CANDIDATES:
C1 | Xemo 500mg Tablet | Age Biotech | Cefuroxime (500mg)
C2 | Ngnac Syrup | BPlus NG Pharmaceuticals | Aceclofenac (50mg) + Paracetamol (125mg)
C3 | Alrin Plus Tablet | Adoc Pharma | Cetirizine (10mg) + Paracetamol (500mg)
C4 | Conand 50 Injection | Medconic Healthcare | Nandrolone Decanoate (50mg)
C5 | Multizine 100mg Tablet | Triko Pharmaceuticals | Thioridazine (100mg)
C6 | Dfly 60K Softgel Capsule | New India Company | Vitamin D3 (60000IU)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**2.**
```text
LINE: 7 दिन बाद दिखाएं
CANDIDATES:
C1 | Cetzone 125mg Injection | Grace Drugs & Pharmaceuticals | Ceftriaxone (125mg)
C2 | Braincit-P Tablet | Medsea Healthcare Pvt Ltd | Citicoline (500mg) + Piracetam (800mg)
C3 | Emeram O 8mg Tablet | Om Hare Ram Healthcare Pvt Ltd | Ondansetron (8mg)
C4 | Rtsunate 120mg Injection | Themis Medicare Ltd | Artesunate (120mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**3.**
```text
LINE: Steam inhalation twice daily
CANDIDATES:
C1 | Expent 250mg Tablet | Wockhardt Ltd | Pyrantel Pamoate (250mg)
C2 | Mycoclin 500mg Tablet VT | Canixa Life Sciences Pvt | Sertaconazole (500mg)
C3 | Scabenil Lotion | Psychotropics India Ltd | Permethrin (5% w/v)
C4 | Cvdol-CR 10 Tablet | Care Formulation Labs Pvt Ltd | Carvedilol (10mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**4.**
```text
LINE: रोज़ 6 मिनट टहलें
CANDIDATES:
C1 | Efon 40mg Capsule | Elikem Pharmaceuticals Pvt Ltd | Fluoxetine (40mg)
C2 | Olazm 10mg Tablet | Surge Pharmaceuticals Pvt Ltd | Olanzapine (10mg)
C3 | Raghurox 500mg Tablet | Godrams Lifeline | Cefuroxime (500mg)
C4 | Tozar CV 250mg/125mg Tablet | Trikut Humanities Bio Science Pvt Ltd | Amoxycillin  (250mg) + Clavulanic Acid (125mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**5.**
```text
LINE: Steam inhalation twice daily
CANDIDATES:
C1 | Coside Plus Oral Suspension | Canvarzys Healthcare Ltd | Ivermectin  (1.5mg) + Albendazole (200mg)
C2 | Mikapoz 500mg Injection | Ropoz Lifesciences Private Limited | Amikacin (500mg)
C3 | K-Cefod Dry Syrup | Krishgir Pharmaceuticals Pvt Ltd | Cefpodoxime Proxetil (50mg/5ml)
C4 | Rosumence F 160mg/10mg Tablet | Immence Life Sciences Pvt Ltd | Fenofibrate (160mg) + Rosuvastatin (10mg)
C5 | Iofen 100mg Tablet | Dion Pharmaceuticals | Aceclofenac (100mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**6.**
```text
LINE: Steam inhalation twice daily
CANDIDATES:
C1 | Restpride 50 Tablet | Matias Healthcare Pvt Ltd | Amisulpride (50mg)
C2 | Softazid 1gm Injection | Soft Pharmaceuticals | Ceftazidime (1gm)
C3 | Pentoden-D SR 30mg/40mg Capsule | Welgenic Pharma | Domperidone (30mg) + Pantoprazole (40mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**7.**
```text
LINE: Plenty of oral fluids
CANDIDATES:
C1 | Gemton Max Softgel Capsule | Care Formulation Labs Pvt Ltd | Eicosapentaenoic Acid (180mg) + Docosahexanoic acid(DHA) (120mg)
C2 | Warine S 1000mg/500mg Injection | Grapple Life Sciences Pvt Ltd | Ceftriaxone (1000mg) + Sulbactam (500mg)
C3 | Dicewin Capsule | TBG pharma ltd | Diacerein (50mg)
C4 | Fungiker 150mg Tablet | Biocare Remedies | Fluconazole (150mg)
C5 | Dapares 10mg Tablet | Elera Pharma | Dapagliflozin (10mg)
C6 | Nimjim 100mg Tablet MD | Smotec Pharmaceuticals | Nimesulide (100mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**8.**
```text
LINE: KFT, USG abdomen, Serum creatinine - repeat after 21 days
CANDIDATES:
C1 | Ucox O Suspension | Lanark Laboratories Pvt Ltd | Sucralfate (1000mg) + Oxetacaine (20mg)
C2 | Blemon L 5mg/10mg Tablet | Blesslife healthcare | Levocetirizine (5mg) + Montelukast (10mg)
C3 | Hitman-Nx 250mg Injection | Taj Pharma India Ltd | Testosterone (250mg)
C4 | Ablung 100mg Capsule | Cipla Ltd | Acebrophylline (100mg)
C5 | Lanopin 10mg Tablet MD | Molekule India Pvt Ltd | Olanzapine (10mg)
C6 | Silomax D 8mg/0.5mg Capsule | Lividus Pharmaceuticals Pvt Ltd | Silodosin (8mg) + Dutasteride (0.5mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**9.**
```text
LINE: USG abdomen, LFT - repeat after 14 days
CANDIDATES:
C1 | Lorariv 10mg Tablet | East African (India) Overseas | Loratadine (10mg)
C2 | Baclomed-XL 20 Tablet | Medon Pharmaceuticals Pvt Ltd | Baclofen (20mg)
C3 | Compod 200mg Tablet | Comed Chemicals Ltd | Cefpodoxime Proxetil (200mg)
C4 | Manza 10mg Tablet | Orchid Chemicals & Pharmaceuticals Ltd | Olanzapine (10mg)
C5 | Lorvaz 25mg Tablet | Edinburgh Pharmaceuticals | Losartan (25mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**10.**
```text
LINE: 5 din aaram karein
CANDIDATES:
C1 | Vrital H 40mg/12.5mg Tablet | Vrinda Life | Telmisartan (40mg) + Hydrochlorothiazide (12.5mg)
C2 | Tolaxant D 150mg/50mg Tablet | Galaxus Pharmaceuticals | Tolperisone (150mg) + Diclofenac (50mg)
C3 | Ceromat 90mg Tablet | Matias Healthcare Pvt Ltd | Cerebroprotein Hydrolysate (90mg)
C4 | Alernem M Syrup | Aeryn Lifesciences Pvt Ltd | Levocetirizine (2.5mg) + Montelukast (4mg)
C5 | Azitress 200mg Oral Suspension | Tresco Lab | Azithromycin (200mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## rx / resolved (1252 rows in the set)

**1.**
```text
LINE: Cefto. 1000mg sote samay x 30 din
CANDIDATES:
C1 | Cefcor-SL Injection | Corvin Pharmaceuticals | Ceftriaxone (1000mg) + Sulbactam (500mg)
C2 | Nopod-CV Tablet | Sepik Life Sciences | Cefpodoxime Proxetil (200mg) + Clavulanic Acid (125mg)
C3 | Chloraxin 500mg Capsule | Cipla Ltd | Chloramphenicol (500mg)
C4 | Xilia-M 2 Forte Tablet PR | Emcure Pharmaceuticals Ltd | Glimepiride (2mg) + Metformin (1000mg)
C5 | Ceftozom 1000mg Injection | Zoom Healthcare | Ceftazidime (1000mg)
C6 | Utroxi TH 60mg/4mg Tablet | Yodley Life Sciences Private Limited | Etoricoxib (60mg) + Thiocolchicoside (4mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C5","salts":[{"name":"ceftazidime","strength":1000,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":{"freq":"HS","days":30}}
```

**2.**
```text
LINE: Inj. D Pime TZ 1000mg/125mg din me ek baar 5 din tak
CANDIDATES:
C1 | Dpigli 15mg/2mg Tablet | DMK India Healthcare | Pioglitazone (15mg) + Glimepiride (2mg)
C2 | Dpime XP 1000mg/125mg Injection | Dr. D Pharma | Cefepime (1000mg) + Tazobactum (125mg)
C3 | D Pime TZ 1000mg/125mg Injection | Dr. Edwin Lab | Cefepime (1000mg) + Tazobactum (125mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"cefepime","strength":1000,"unit":"mg"},{"name":"tazobactam","strength":125,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":{"freq":"OD","days":5}}
```

**3.**
```text
LINE: T. Novospas din mein 2 baar 14 din
CANDIDATES:
C1 | Timur A 40mg/5mg Tablet | Riyadh Pharmaceutical | Telmisartan (40mg) + Amlodipine (5mg)
C2 | Novospas Tablet | Captab Biotec | Chlordiazepoxide (5mg) + Clidinium (2.5mg)
C3 | Novabolin 25mg Injection | Kindcare Pharmaceutical | Nandrolone Decanoate (25mg)
C4 | Glictrue M 80mg/500mg Tablet SR | Cadbless Life Care | Gliclazide (80mg) + Metformin (500mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C2","salts":[{"name":"chlordiazepoxide","strength":5,"unit":"mg"},{"name":"clidinium","strength":2.5,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"BD","days":14}}
```

**4.**
```text
LINE: Ryclav bd x15d
CANDIDATES:
C1 | Ryclav Dry Syrup | Sristi Pharmaceuticals | Amoxycillin  (200mg/5ml) + Clavulanic Acid (28.5mg/5ml)
C2 | Rycef 250mg Injection | Rudolf Life Sciences Pvt Ltd | Ceftriaxone (250mg)
C3 | Ryclav 250mg/125mg Tablet | Sristi Pharmaceuticals | Amoxycillin  (250mg) + Clavulanic Acid (125mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"amoxicillin","strength":250,"unit":"mg"},{"name":"clavulanic acid","strength":125,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"BD","days":15}}
```

**5.**
```text
LINE: PULMOCEF sirf subah 14 din tak
CANDIDATES:
C1 | Pulmodox 400mg Tablet | TTK Healthcare Ltd | Doxofylline (400mg)
C2 | Pul ED 5mg Tablet | Truelight Life Sciences Pvt Ltd | Tadalafil (5mg)
C3 | Pulmocef 1500mg Injection | Micro Labs Ltd | Cefuroxime (1500mg)
C4 | Pulmokast L 5 mg/10 mg Tablet | Serve Pharmaceuticals | Levocetirizine (5mg) + Montelukast (10mg)
C5 | Pulmokast 10mg Tablet | Serve Pharmaceuticals | Montelukast (10mg)
C6 | Predzen 40mg Injection | Ikon Remedies Pvt Ltd | Methylprednisolone (40mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"cefuroxime","strength":1500,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":{"freq":"1-0-0","days":14}}
```

**6.**
```text
LINE: Inj. DRLOON 100MG 1-1-1 for 3 days before food
CANDIDATES:
C1 | Drolon 25mg Injection | Cadwell Pharma Private Limited | Nandrolone Decanoate (25mg)
C2 | Drolon 100mg Injection | Cadwell Pharma Private Limited | Nandrolone Decanoate (100mg)
C3 | Drolon 50mg Injection | Cadwell Pharma Private Limited | Nandrolone Decanoate (50mg)
C4 | Drotal-M Tablet | Metlar Formulations | Drotaverine (80mg) + Mefenamic Acid (250mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C2","salts":[{"name":"nandrolone decanoate","strength":100,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":{"freq":"1-1-1","days":3}}
```

**7.**
```text
LINE: EdoxCV 200mg/125mg three times a day x 10 days
CANDIDATES:
C1 | Omin 20 Capsule | Insight Labz | Omeprazole (20mg)
C2 | Edoclav 500mg/125mg Tablet | Edolf Healthcare Pvt Ltd | Amoxycillin  (500mg) + Clavulanic Acid (125mg)
C3 | E Doxim 100mg Tablet | Ecstasy Biotech Pvt Ltd | Cefpodoxime Proxetil (100mg)
C4 | Edox-CV 200mg/125mg Tablet | Unikind Pharma | Cefpodoxime Proxetil (200mg) + Clavulanic Acid (125mg)
C5 | Canyn O 200mg/200mg Tablet | Taksa LIfe Sciences | Cefpodoxime Proxetil (200mg) + Ofloxacin (200mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C4","salts":[{"name":"cefpodoxime","strength":200,"unit":"mg"},{"name":"clavulanic acid","strength":125,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"TDS","days":10}}
```

**8.**
```text
LINE: Syr Dxin HS x 3d before food
CANDIDATES:
C1 | Dextracort 6mg Tablet | Esma Formulations | Deflazacort (6mg)
C2 | Dexarab IT 20mg/150mg Capsule | Megnesia Neurocare | Rabeprazole (20mg) + Itopride (150mg)
C3 | Dexolan Capsule MR | Waterley Pharmaceuticals Pvt Ltd | Dexlansoprazole (60mg)
C4 | Nitrovir 50mg Injection | Chandra Bhagat Pharma Pvt Ltd | Nitroglycerin (50mg/10ml)
C5 | Dexin Syrup | Eden Healthcare Pvt Ltd | Cefalexin (125mg)
C6 | Dexasone 0.5mg Tablet | Cadila Pharmaceuticals Ltd | Dexamethasone (0.5mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C5","salts":[{"name":"cefalexin","strength":125,"unit":"mg"}],"form":"syrup","release":"plain","per":"5 ml","sig":{"freq":"HS","days":3}}
```

**9.**
```text
LINE: Inj Nosocf T 500 mg/62.5 mg ek subah ek shaam x 30 din
CANDIDATES:
C1 | Oxetius 37.5mg Tablet CR | Enrico Pharmaceuticals | Paroxetine (37.5mg)
C2 | Insumet 1000mg Tablet SR | Cadila Pharmaceuticals Ltd | Metformin (1000mg)
C3 | Noscab Lotion | Ethinext Pharma | Permethrin (5% w/v)
C4 | Cypon G Syrup Ginger | Geno Pharmaceuticals Ltd | Cyproheptadine (2mg/5ml) + Tricholine Citrate (275mg/5ml)
C5 | Nosocef T 500 mg/62.5 mg Injection | Wockhardt Ltd | Ceftriaxone (500mg) + Tazobactum (62.5mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C5","salts":[{"name":"ceftriaxone","strength":500,"unit":"mg"},{"name":"tazobactam","strength":62.5,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":{"freq":"1-0-1","days":30}}
```

**10.**
```text
LINE: T. Atloma 5mg/50mg if needed for 10 days
CANDIDATES:
C1 | Rutonac Tablet | ICI Healthcare Pvt Ltd | Trypsin (48mg) + Bromelain (96mg)
C2 | Cefcon 50 Dry Syrup | Catholicon Pharmaceuticals Pvt Ltd | Cefpodoxime Proxetil (50mg)
C3 | Atloma 5mg/50mg Tablet | Q Check Speciality Care | Amlodipine (5mg) + Atenolol (50mg)
C4 | Atlox OZ Cream | Atsun Life Sciences | Ofloxacin (0.75% w/w) + Ornidazole (2% w/w)
C5 | Atlotram 100mg Injection | Skywell Healthcare Pvt Ltd | Tramadol (100mg)
C6 | Preddy 8mg Tablet | Rebanta Health Care (P) Limited | Methylprednisolone (8mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"amlodipine","strength":5,"unit":"mg"},{"name":"atenolol","strength":50,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"SOS","days":10}}
```

## strip / composition_incomplete (102 rows in the set)

**1.**
```text
<<<
Each tablet contains:
Sodium Bicarbonate BP
Store below 30°C.
बच्चों की पहुँच से दूर रखें
B.No. QA40825  Mfg. 08/2026  Exp. 08/2028
M.R.P. Rs. 15.47 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**2.**
```text
<<<
B.No. ZG70349  Mfg. 05/2025  Exp. 05/2027
Dosage: As directed by the Physician.
Colour: Titanium Dioxide IP
M.R.P. Rs. 16.50 incl. of all taxes
Store in a cool, dry place. Protect from light.
Gel contains:
Nimesulide IP
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**3.**
```text
<<<
GAIRON 200MG SOFT GELATIN CAPSULE
Each capsule contains: Progesterone Natural Micronized USP
Colour: Sunset Yellow FCF
Colours: Red Oxide of Iron and Titanium Dioxide IP
ठंडी और सूखी जगह पर रखें
B.No. DX81147  Mfg. 05/2024  Exp. 05/2026
M.R.P. Rs. 270.00 incl. of all taxes
Manufactured by: Gaiety Life
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**4.**
```text
<<<
Anpress H 0.5mg Tablet
Each uncoated tablet contains: Alprazolam BP
B.No. JR84283  Mfg. 10/2026  Exp. 10/2028
Marketed by: Medicraft Group
Store below 30°C.
M.R.P. Rs. 21.00 incl. of all taxes
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**5.**
```text
<<<
Cetlordz 5 Tablet
M.R.P. Rs. 70.00 incl. of all taxes
Colour: Titanium Dioxide IP
B.No. VP39246  Mfg. 02/2025  Exp. 02/2027
Dosage: As directed by the Physician.
Manufactured by: Indolands Pharma Pvt Ltd
Store below 30°C.
Each tablet contains: Levocetirizine Dihydrochloride USP eq. to Levocetirizine, Benzyl Alcohol IP 1% w/w (as preservative)
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**6.**
```text
<<<
Each prolonged-release tablet contains:
Metformin USP
Colour: Titanium Dioxide IP
B.No. KC24905  Mfg. 11/2026  Exp. 11/2028
M.R.P. Rs. 10.79 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**7.**
```text
<<<
Each tablet contains:
Montelukast Sodium IP eq. to Montelukast
Colours: Red Oxide of Iron and Titanium Dioxide IP
Excipients q.s.
Store in a cool, dry place. Protect from light.
B.No. NW96295  Mfg. 09/2025  Exp. 09/2027
M.R.P. Rs. 15.47 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**8.**
```text
<<<
ROMBIPRA 20MG TABLET
B.No. UC16230  Mfg. 07/2024  Exp. 07/2026
बच्चों की पहुँच से दूर रखें
M.R.P. Rs. 40.00 incl. of all taxes
Marketed by: Rhombus Pharma Pvt Ltd
Each tablet contains:
Rabeprazole IP
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
Excipients q.s.
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**9.**
```text
<<<
PODLEX 50MG DRY SYRUP
Each 5 ml contains: Cefpodoxime IP
In a flavoured syrupy base q.s.
Colour: Sunset Yellow FCF
Store in a cool, dry place. Protect from light.
Dosage: As directed by the Physician.
B.No. KV84873  Mfg. 05/2025  Exp. 05/2027
M.R.P. Rs. 60.00 incl. of all taxes
Mfd. by: Farlex Pharmaceuticals Pvt Ltd
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**10.**
```text
<<<
Each tablet contains: Levothyroxine IP, Chlorocresol IP 0.1% w/w (as preservative)
Dosage: As directed by the Physician.
Colours: Red Oxide of Iron and Titanium Dioxide IP
B.No. HZ40370  Mfg. 02/2024  Exp. 02/2026
M.R.P. Rs. 42.19 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## strip / not_a_medicine (105 rows in the set)

**1.**
```text
<<<
Nandini's Camphor
M.R.P. Rs. 163.00 incl. of all taxes
ठंडी और सूखी जगह पर रखें
Keep away from food and children.
Best before 12 months from packaging. Pkd. 10/2025
Ingredients: Water, Hydrochloric Acid 10.5% w/w, Fillers, Colour, Surfactants 12%
Net Wt. 250 g
Customer care: 1800-345-6328
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**2.**
```text
<<<
NANDINI'S SUNSCREEN SPF 30
Cosmetic Lic. No. C/4720
Ingredients: Citric Acid, Phenoxyethanol, Aloe Vera Extract 1%, Sodium Laureth Sulfate, CI 19140
ठंडी और सूखी जगह पर रखें
M.R.P. Rs. 470.00 incl. of all taxes
For external use only.
Net Vol. 900 ml
Best before 18 months from packaging. Pkd. 10/2024
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**3.**
```text
<<<
SHAKTI CAMPHOR
Customer care: 1800-280-3242
Best before 24 months from packaging. Pkd. 06/2024
Net Wt. 500 g
Ingredients: Surfactants 12%, Transfluthrin 0.88% w/w, Water
Keep away from food and children.
M.R.P. Rs. 235.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**4.**
```text
<<<
NANDINI'S INSTANT NOODLES
FSSAI Lic. No. 89531129359916
Best before 9 months from packaging. Pkd. 05/2025
M.R.P. Rs. 198.00 incl. of all taxes
Energy 516 kcal per 100 g, Protein 3 g
Net Wt. 75 g
Ingredients: Rice Flour, Garlic Powder, Dried Mango, Spices (3%), Jaggery
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**5.**
```text
<<<
Pahadi Honey
Ingredients: Milk Solids 2%, Rice Flour, Raising Agent (INS 500)
FSSAI Lic. No. 54705499765926
Energy 260 kcal per 100 g, Protein 20 g
Best before 6 months from packaging. Pkd. 08/2025
M.R.P. Rs. 283.00 incl. of all taxes
Net Wt. 150 g
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**6.**
```text
<<<
GOPAL SANDAL SOAP
For external use only.
Cosmetic Lic. No. C/4539
Best before 6 months from packaging. Pkd. 03/2026
Net Wt. 400 g
Ingredients: Cocamidopropyl Betaine, Glycerin, Aqua
M.R.P. Rs. 275.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**7.**
```text
<<<
Aroma Rose Water
M.R.P. Rs. 366.00 incl. of all taxes
Best before 12 months from packaging. Pkd. 09/2024
Net Vol. 500 ml
For external use only.
Cosmetic Lic. No. C/8471
Ingredients: Glycerin, Sodium Laureth Sulfate, Aloe Vera Extract 1%, Fragrance, Aqua
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**8.**
```text
<<<
Sunehra Detergent Powder
Keep away from food and children.
Best before 18 months from packaging. Pkd. 12/2025
Ingredients: Fillers, Transfluthrin 0.88% w/w, Hydrochloric Acid 10.5% w/w
Customer care: 1800-350-6320
M.R.P. Rs. 429.00 incl. of all taxes
Net Wt. 75 g
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**9.**
```text
<<<
GREEN LEAF CAMPHOR
Ingredients: Pine Oil 2%, Hydrochloric Acid 10.5% w/w, Water, Colour
Customer care: 1800-203-1186
M.R.P. Rs. 422.00 incl. of all taxes
Net Wt. 50 g
Keep away from food and children.
Best before 3 months from packaging. Pkd. 12/2026
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**10.**
```text
<<<
GOPAL DISHWASH BAR
Customer care: 1800-156-3402
Ingredients: Water, Pine Oil 2%, Soda Ash
Best before 6 months from packaging. Pkd. 01/2026
Net Vol. 150 ml
M.R.P. Rs. 133.00 incl. of all taxes
Keep away from food and children.
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## strip / resolved (1018 rows in the set)

**1.**
```text
<<<
Voglimac GM 1 HD Tablet
Each film coated tablet contains:
Glimepiride IP 1 rng, Metformin USP 500mg
Colour: Titanium Dioxidc IP
Colours: Red Oxide of Iron and Titanium Dioxide IP
B.No. WG37703  Mfg. 03/2024  Exp. 03/2026
M.R.P.
Rs. 156.00 incl. of al1 taxes
Marketed by: Macleods Pharmaceuticals Pvt Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"glimepiride","strength":1,"unit":"mg"},{"name":"metformin","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

**2.**
```text
<<<
Syspride Mps 125mg/10mg Tablet
Each uncoated tablet contains:
Cisapride USP 125 mg
Methylpolysiloxane IP 10 mg
Store in a cool, dry place. Protect from light.
B.No. FY81965  Mfg. 07/2026  Exp. 07/2028
M.R.P. Rs. 37.00 incl. of all taxes
Mfd. by: Systopic Laboratories Pvt Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"cisapride","strength":125,"unit":"mg"},{"name":"methylpolysiloxane","strength":10,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

**3.**
```text
<<<
TORACIN 60MG INJECTION
Each vial contains: Tobramycin IP 60 mg
Colour: Sunset Yellow FCF
Dosage: As directed by the Physician.
B.No. AM34848  Mfg. 03/2024  Exp. 03/2026
M.R.P. Rs. 70.00 incl. of all taxes
Manufactured by: Marc Laboratories Pvt Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"tobramycin","strength":60,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":null}
```

**4.**
```text
<<<
Reondon Injcction
Each ampoule contains:
Ondansctron Hydrochloride
U5P eq. to Ondansetron 2mg
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to bc sold by retail without thc prescription of a Registered Medical Practltioner.
Store below 30°C.
8.No. EZ4938  Mfg. 05/2024  Exp. 05/2026
M.R.P. Rs. 19.00 incl. of all taxes
Manufactured by: Reltic Labs
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"ondansetron","strength":2,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":null}
```

**5.**
```text
<<<
Escil 10 Tablet
Each tablet contains: Escitalopram BP 10mg
Keep out of reach of children.
Store in a cool, dry place. Protect from light.
B.No. WY50709  Mfg. 07/2024  Exp. 07/2026
M.R.P. Rs. 85.00 incl. of all taxes
Mfd. by: Abseil Pharmaceticals Pvt Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"escitalopram","strength":10,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

**6.**
```text
<<<
Doloxy-CV 1.2gm Injection
Each ampoule contains: Potassium Clavulanate USP eq. to Clavulanic Acid 200mg; Amoxycillin Trihydrate IP eq. to Amoxicillin 1000 mg
Colour: Titanium Dioxide IP
B.No. GY56773  Mfg. 09/2024  Exp. 09/2026
M.R.P. Rs. 127.50 incl. of all taxes
Manufactured by: Dolvis Bio Pharma Pvt Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"amoxicillin","strength":1000,"unit":"mg"},{"name":"clavulanic acid","strength":200,"unit":"mg"}],"form":"injection","release":"plain","per":null,"sig":null}
```

**7.**
```text
<<<
Briscef Dry Syrup
Each 5 ml contains:
Cefixlme IP 50mg, Methylparaben IP 0.18% w/v (as preservative)
Store below 30°C.
Colour: Sunset Yellow FCF
B.No. NM95340  Mfg. 03/2025  Exp. 03/2027
M.R.P. Rs. 49.00 incl. of all taxes
Mfd. by: Briscon Remedles
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"cefixime","strength":50,"unit":"mg"}],"form":"suspension","release":"plain","per":"5 ml","sig":null}
```

**8.**
```text
<<<
ABICET-M TABLET
बच्चों की पहुँच से दूर रखें
Keep out of reach of children.
Each tablet contalns: Montelukast BP 10 MG
Levocetirizine IP 5 mg
B.No. HC93137  Mfg. 05/2024  Exp. 05/2026
M.R.P. Rs. 110.00 incl. of all taxes
Colour: Sunset Yellow FCF
Manufactured by: Alpic Biotech Ltd
Colour:
Titanium Dioxide IP
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"levocetirizine","strength":5,"unit":"mg"},{"name":"montelukast","strength":10,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

**9.**
```text
<<<
Each tablet contains: Lorazepam IP 2 mg
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
B.No. FH14338  Mfg. 06/2025  Exp. 06/2027
M.R.P. Rs. 12.38 incl. of all taxes
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"lorazepam","strength":2,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

**10.**
```text
<<<
Oral Suspension
Each 5 ml contains:
Paracetamol IP 250 mg, Propylparaben IP 0.02% w/v (as preservative)
Colours: Red Oxide of Iron and Titanium Dioxide IP
B.No. KT48717  Mfg. 08/2024  Exp. 08/2026
M.R.P. Rs. 19.69 incl. of all taxes
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"paracetamol","strength":250,"unit":"mg"}],"form":"suspension","release":"plain","per":"5 ml","sig":null}
```

## strip / unreadable (92 rows in the set)

**1.**
```text
<<<
?EMAK 500?G I▒J~C~IO#
E#▒h ampoul? c▒ntai##: ?mik~cin IP ##~ mg
E~#i?ien~s ~.s.
Col▒ur: Titanium Di?~ide ?P
?~ore b#lo▒ 30°C.
B.??. #E18▒~2  Mf~. ?9/2025  E#p. 09/2~27
#.R.#. Rs. 70.00 in~l. of a#l t~x#s
Mfd. ▒y: Impile▒ ▒ifesc~e?ce
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**2.**
```text
<<<
Ni#se~-P Tabl~t
Each tabl?t ~ontai▒▒:
~imesulid# IP ▒~? mg, P##aceta▒ol BP #▒▒ mg
Colour: ~itaniu▒ Dioxide IP
C?l?~▒: Sunse▒ Y?▒low FCF
SCHE▒ULE H PRESC#IPTION DRUG - CAUT~ON: Not to b~ ~old by #et?~l with▒▒? #he prescription of a #egis~#?ed Me▒ical Pra~ti#ion?~.
▒.No. LM95166  M▒g. 02/2026  Exp. 0▒/~028
M.R.P. Rs. ~~.~0 in▒l. o# ?ll taxes
Mfd. b?: #e?t~c He#lthc#r? ~vt Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**3.**
```text
<<<
At#rvam#x 4#mg T▒▒le▒
Each tabl▒t contain#: A?or#~s▒a▒in Calciu~ #P eq. to A~orvasta#in #? MG
SCH#DUL▒ # PRESCRIPTION DRUG - C#UTION: No~ to be #ol# by retail without ~he pres▒ri?tio~ ?f a Regist~red Med#c▒l ▒ract?#io▒?▒.
▒च्?ों की पहुँ~ #े दूर रखें
B.No. TR6513#  M▒g. 1?/2025  E#p. ~#/2?27
M.R.P. #~. 145.0▒ i▒cl. of al▒ t~xe?
#fd. ▒y: B#▒ama▒ ▒emedies
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**4.**
```text
<<<
D~ca-#ur#?in 100mg I▒j~ction
E?c? vial ?o~t?ins: #an?rol▒ne Dec▒noa?e ~P ~?~ M▒
Do~??e: A~ di#ec~ed by ~## Phy~ic#▒n.
Keep out o~ re~▒h o? ch#ldre?.
Excipi~nts q.s.
खुराक: चि?ित्सक ?े निर्देशानु▒ार
#.No. C▒~7046  Mfg. ▒2/2026  Exp. #2/▒02▒
M.R.P. Rs. 161.35 incl. of all t▒xe#
M▒nufa?▒u▒ed by: Ta# Pha##a ~?dia Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**5.**
```text
<<<
WO~ZOK 200 C##S~LE
E##h h?~d ge▒a▒▒~ ?ap#ule co#ta~ns:
#traconaz▒le U#P ▒?~mg
Keep out o? r#~ch o~ ▒hildren.
~osage: A? #?r~~#~d by the ▒hysician.
ब▒्~ों ▒ी प~ुँच से दूर र#ें
B.N#. X~44~58  M?g. ▒▒/?024  Exp. 05/20##
M.~.P. Rs. ?67.0# incl. o? a#l taxes
Man?factured b~: Gettin Lifescienc▒s Pvt. Lt?.
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**6.**
```text
<<<
~olo▒p▒n P Tab~et
?ac# uncoated table▒ contains:
Paracetamo# Acetam?##phe? ▒? ▒▒? MG
T#ama#?l I? #▒.? mg
▒osag▒: ?s ~i#e▒▒e~ by #?e Physi▒ian.
Exc?pien#s q.s.
Store ?e~o# 3?°C.
?.No. UZ430?7  Mfg. 09/~024  #x~. 0#/2026
M.R.P. Rs. 55.00 incl. of all taxes
#?d. by: Emcure Pha#mace#~i~als Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**7.**
```text
<<<
O~ITOP 4~?G INJEC?ION
Each ##pou#▒ con~ains:
▒~n#oprazole Sod?um Se#quihyd?ate ?▒ ?quiva~ent to Pan▒op~az▒l~ ~▒ mg
#CH#DULE H PRES▒RIPTION ??#G - CA?TION: Not ▒o be sold by reta?l w▒▒hou~ the p#escription of a R▒▒ister#d M?~ical Pr~c?it?oner.
Colo▒rs: R#d O?id~ ~f Iron #n? T#ta#~u~ D▒ox~de IP
Keep out ▒f re~ch o▒ ~hi?d~en.
खुराक: #ि~ि▒्सक ▒े निर्▒ेशानुसार
B.No. PV60639  M?▒. ?6/▒#26  Exp. 0#/2#2?
M.~.~. Rs. #4.90 ~##l. o? all taxes
Mfd. by: #?ion Biote~h #vt Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**8.**
```text
<<<
N#MTRACK 100MG TA▒L~T
M.R.P. Rs. 50.#0 incl. o# all t▒?~s
B.▒o. ▒U9#890  Mfg. #6/2~26  Exp. 06/202▒
#ac▒ uncoated t?blet contain▒:
N~m▒sulide USP ~~# ?g
Marke?ed ~y: Vit▒ Bona #ife#ci▒n?e?
▒o~?ur#: Red Oxid# o# Ir~n an▒ ▒?ta~?u? ▒i▒x?#▒ #P
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**9.**
```text
<<<
B.No. LH2?2~#  Mfg. 04/2▒26  Ex~. 04/2028
Each uncoated tab#e? ~ontai~s: Flu#▒na▒ole BP ▒?~mg
खुराक: #ि▒ित्सक के निर्देशानु?ार
?olour: Su#set Yellow #CF
#.?.#. #s. 9.#8 inc~. of all ##xe▒
Colo~r▒: Re▒ Oxide of Iro▒ an~ Titanium #ioxide I#
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

**10.**
```text
<<<
?A▒OZE# CV D▒Y ?YRUP
E#c▒ # ml co?t~ins:
▒▒f?x~?▒ USP ~? mg, Cl▒v##anic A▒id IP ?#.▒#m?
Store be?ow 30°C.
ब#्?ों की ?▒ुँ▒ ▒े दू# रखें
B.No. VF20▒16  M▒g. 03/2▒#?  Exp. 03/202~
?.R.P. R~. 89.00 incl. of all ▒a▒~s
M?d. by: I#?o-Asia Phar#a Car?
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```
