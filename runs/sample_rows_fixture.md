# Ten generated rows of each kind (from the fixture)

Training-side rows. **Fixture prices and product choices are test data, not results.**

## rx / ambiguous_product

`train-rx-000015` noise=none lang=en source=brand

```
LINE: DOLO BD before food
CANDIDATES:
C1 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C2 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C3 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C4 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C5 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C6 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":null}}
```

`train-rx-000041` noise=none lang=hi-mixed source=brand

```
LINE: T. Dolo सुबह एक 30 दिन खाली पेट
CANDIDATES:
C1 | Calpol 650mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (650mg)
C2 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C3 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-0","days":30}}
```

`train-rx-000059` noise=none lang=en source=brand

```
LINE: telma 1 - 0 - 1
CANDIDATES:
C1 | Taxim-O 200 Tablet | Alkem Laboratories Ltd | Cefixime (200mg)
C2 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C3 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C4 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-1","days":null}}
```

`train-rx-000102` noise=none lang=hinglish source=brand

```
LINE: TAB Calpol zaroorat padne par 15 din tak khali pet
CANDIDATES:
C1 | Calpol 650mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (650mg)
C2 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C3 | Calpol 500mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (500mg)
C4 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"SOS","days":15}}
```

`train-rx-000104` noise=none lang=hi-mixed source=brand

```
LINE: Tab Ecosp. दिन में तीन बार 10 दिन
CANDIDATES:
C1 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C2 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C3 | Ecosprin 150 Tablet | USV Ltd | Aspirin (150mg)
C4 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C5 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C6 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"TDS","days":10}}
```

`train-rx-000118` noise=none lang=en source=brand

```
LINE: ECOSPRIN 1-1-1 x10d
CANDIDATES:
C1 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C2 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C3 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C4 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C5 | Ecosprin 150 Tablet | USV Ltd | Aspirin (150mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-1-1","days":10}}
```

`train-rx-000128` noise=none lang=hi-mixed source=brand

```
LINE: Tab DOLO सोने से पहले
CANDIDATES:
C1 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C2 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
C3 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C4 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C5 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"HS","days":null}}
```

`train-rx-000130` noise=none lang=en source=brand

```
LINE: Tab Telma tds x 15d
CANDIDATES:
C1 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
C2 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C3 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C4 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"TDS","days":15}}
```

`train-rx-000163` noise=none lang=en source=brand

```
LINE: Tab. DOLO tds 14 days
CANDIDATES:
C1 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C2 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
C3 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C4 | Pantocid 40 Tablet | Sun Pharmaceutical Industries Ltd | Pantoprazole (40mg)
C5 | Crocin Advance 500mg Tablet | GlaxoSmithKline Consumer Healthcare | Paracetamol (500mg)
C6 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"TDS","days":14}}
```

`train-rx-000177` noise=none lang=en source=brand

```
LINE: Tab TELMA 1-1-1 for 14 days
CANDIDATES:
C1 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
C2 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C3 | Crocin Advance 500mg Tablet | GlaxoSmithKline Consumer Healthcare | Paracetamol (500mg)
C4 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C5 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
C6 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
```
```json
{"decision":"needs_clarification","reason":"ambiguous_product","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-1-1","days":14}}
```

## rx / no_candidate_match

`train-rx-000006` noise=none lang=hinglish source=brand

```
LINE: TAB GLYCOMET 500 sirf raat ko x 15 din
CANDIDATES:
C1 | Montair LC Tablet | Cipla Ltd | Levocetirizine (5mg) + Montelukast (10mg)
C2 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C3 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C4 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
C5 | Pan-D Capsule PR | Alkem Laboratories Ltd | Domperidone (30mg) + Pantoprazole (40mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"0-0-1","days":15}}
```

`train-rx-000012` noise=none lang=en source=brand

```
LINE: Tab. Montair LC 1 - 0 - 1 p.c.
CANDIDATES:
C1 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C2 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C3 | Voveran SR 100 Tablet | Dr Reddy's Laboratories Ltd | Diclofenac (100mg)
C4 | Combiflam Tablet | Sanofi India Ltd | Ibuprofen (400mg) + Paracetamol (325mg)
C5 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-1","days":null}}
```

`train-rx-000056` noise=none lang=en source=brand

```
LINE: TAB Moxikind CV 625 1-1-1 x 3d
CANDIDATES:
C1 | Voveran SR 100 Tablet | Dr Reddy's Laboratories Ltd | Diclofenac (100mg)
C2 | Pan-D Capsule PR | Alkem Laboratories Ltd | Domperidone (30mg) + Pantoprazole (40mg)
C3 | Combiflam Tablet | Sanofi India Ltd | Ibuprofen (400mg) + Paracetamol (325mg)
C4 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-1-1","days":3}}
```

`train-rx-000073` noise=none lang=en source=brand

```
LINE: Tab CALPOL 0-0-1 for 10 days p.c.
CANDIDATES:
C1 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C2 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C3 | Pantocid 40 Tablet | Sun Pharmaceutical Industries Ltd | Pantoprazole (40mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"0-0-1","days":10}}
```

`train-rx-000084` noise=none lang=hinglish source=brand

```
LINE: T. dolo 500 roz ek baar 10 din tak khali pet
CANDIDATES:
C1 | Calpol 500mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (500mg)
C2 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
C3 | Augmentin 625 Duo Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C4 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
C5 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C6 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"OD","days":10}}
```

`train-rx-000101` noise=none lang=en source=brand

```
LINE: Tab LOSAR 50 1 - 0 - 0 x14d after food
CANDIDATES:
C1 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C2 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C3 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
C4 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
C5 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-0","days":14}}
```

`train-rx-000126` noise=none lang=hinglish source=brand

```
LINE: Voveran SR roz ek baar 10 din
CANDIDATES:
C1 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
C2 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C3 | Allegra 180mg Tablet | Sanofi India Ltd | Fexofenadine (180mg)
C4 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"OD","days":10}}
```

`train-rx-000140` noise=none lang=hinglish source=brand

```
LINE: Tab Combiflam din me ek baar 15 din tak
CANDIDATES:
C1 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C2 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C3 | Taxim-O 200 Tablet | Alkem Laboratories Ltd | Cefixime (200mg)
C4 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C5 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"OD","days":15}}
```

`train-rx-000162` noise=none lang=en source=brand

```
LINE: Cilox 500 twice a day
CANDIDATES:
C1 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C2 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C3 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C4 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
C5 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
C6 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"BD","days":null}}
```

`train-rx-000169` noise=none lang=en source=brand

```
LINE: T. Clpl 500mg 1 - 0 - 1 x 10d
CANDIDATES:
C1 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
C2 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
C3 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C4 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C5 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C6 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
```
```json
{"decision":"refuse","reason":"no_candidate_match","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":{"freq":"1-0-1","days":10}}
```

## rx / not_a_medicine

`train-rx-000023` noise=none lang=en source=none

```
LINE: Bed rest 10 days
CANDIDATES:
C1 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C2 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
C3 | Pan 40 Tablet | Alkem Laboratories Ltd | Pantoprazole (40mg)
C4 | Taxim-O 200 Tablet | Alkem Laboratories Ltd | Cefixime (200mg)
C5 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
C6 | Pantocid 40 Tablet | Sun Pharmaceutical Industries Ltd | Pantoprazole (40mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000033` noise=none lang=hinglish source=none

```
LINE: namak kam khayein, paani zyada piyein
CANDIDATES:
C1 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C2 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C3 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C4 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000087` noise=none lang=hinglish source=none

```
LINE: TSH report ke saath 2 din baad aayein
CANDIDATES:
C1 | Allegra 180mg Tablet | Sanofi India Ltd | Fexofenadine (180mg)
C2 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C3 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000091` noise=none lang=hinglish source=none

```
LINE: tala hua khana band
CANDIDATES:
C1 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C2 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C3 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C4 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000115` noise=none lang=en source=none

```
LINE: LFT - repeat after 30 days
CANDIDATES:
C1 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
C2 | Omez 20 Capsule | Dr Reddy's Laboratories Ltd | Omeprazole (20mg)
C3 | Ciplox 500 Tablet | Cipla Ltd | Ciprofloxacin (500mg)
C4 | Pan-D Capsule PR | Alkem Laboratories Ltd | Domperidone (30mg) + Pantoprazole (40mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000159` noise=none lang=en source=none

```
LINE: Follow up in OPD after 15 days with LFT, ECG, Serum creatinine
CANDIDATES:
C1 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C2 | Pan-D Capsule PR | Alkem Laboratories Ltd | Domperidone (30mg) + Pantoprazole (40mg)
C3 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
C4 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C5 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C6 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000175` noise=none lang=hinglish source=none

```
LINE: 21 din baad dikhayein
CANDIDATES:
C1 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C2 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C3 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
C4 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C5 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000176` noise=none lang=en source=none

```
LINE: Adv: Serum creatinine
CANDIDATES:
C1 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C2 | Taxim-O 200 Tablet | Alkem Laboratories Ltd | Cefixime (200mg)
C3 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C4 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
C5 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
C6 | Rantac 150 Tablet | J B Chemicals and Pharmaceuticals Ltd | Ranitidine (150mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000289` noise=none lang=hi-mixed source=none

```
LINE: भाप लें, दिन में 2 बार
CANDIDATES:
C1 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
C2 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C3 | Calpol 650mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (650mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-rx-000321` noise=none lang=hinglish source=none

```
LINE: namak kam khayein, paani zyada piyein
CANDIDATES:
C1 | Augmentin 625 Duo Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C2 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C3 | Combiflam Tablet | Sanofi India Ltd | Ibuprofen (400mg) + Paracetamol (325mg)
C4 | Allegra 180mg Tablet | Sanofi India Ltd | Fexofenadine (180mg)
C5 | Omez 20 Capsule | Dr Reddy's Laboratories Ltd | Omeprazole (20mg)
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## rx / resolved

`train-rx-000001` noise=none lang=hinglish source=brand

```
LINE: Tab. Telma 20 1-0-0 x 5 din khane ke baad
CANDIDATES:
C1 | Pantocid 40 Tablet | Sun Pharmaceutical Industries Ltd | Pantoprazole (40mg)
C2 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C3 | Augmentin 625 Duo Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C4 | Telma 80 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (80mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C2","salts":[{"name":"telmisartan","strength":20,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"1-0-0","days":5}}
```

`train-rx-000002` noise=none lang=en source=brand

```
LINE: Tab calpol 500mg 1-1-1 x 3d
CANDIDATES:
C1 | Calpol 500mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (500mg)
C2 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
C3 | Telma 20 Tablet | Glenmark Pharmaceuticals Ltd | Telmisartan (20mg)
C4 | Calpol 650mg Tablet | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (650mg)
C5 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C1","salts":[{"name":"paracetamol","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"1-1-1","days":3}}
```

`train-rx-000003` noise=none lang=en source=brand

```
LINE: Tab ciplox OD x 3 days
CANDIDATES:
C1 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C2 | Azithral 500 Tablet | Alembic Pharmaceuticals Ltd | Azithromycin (500mg)
C3 | Ciplox 500 Tablet | Cipla Ltd | Ciprofloxacin (500mg)
C4 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"ciprofloxacin","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"OD","days":3}}
```

`train-rx-000004` noise=none lang=hinglish source=brand

```
LINE: T. zifi 200 subah dopahar shaam
CANDIDATES:
C1 | Zifi 200 Tablet | FDC Ltd | Cefixime (200mg)
C2 | Dolo 650 Tablet | Micro Labs Ltd | Paracetamol (650mg)
C3 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C4 | Omez 20 Capsule | Dr Reddy's Laboratories Ltd | Omeprazole (20mg)
C5 | Losar 50 Tablet | Unichem Laboratories Ltd | Losartan (50mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C1","salts":[{"name":"cefixime","strength":200,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"1-1-1","days":null}}
```

`train-rx-000005` noise=none lang=en source=brand

```
LINE: Glyomet 500 HS x3d
CANDIDATES:
C1 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
C2 | Omez 20 Capsule | Dr Reddy's Laboratories Ltd | Omeprazole (20mg)
C3 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C4 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C5 | Calpol 250 Suspension | GlaxoSmithKline Pharmaceuticals Ltd | Paracetamol (250mg/5ml)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C3","salts":[{"name":"metformin","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"HS","days":3}}
```

`train-rx-000007` noise=none lang=hi-mixed source=brand

```
LINE: OKCT 10MG सोने से पहले 15 दिन तक
CANDIDATES:
C1 | Pan 40 Tablet | Alkem Laboratories Ltd | Pantoprazole (40mg)
C2 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
C3 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C4 | Okacet 10mg Tablet | Cipla Ltd | Cetirizine (10mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C4","salts":[{"name":"cetirizine","strength":10,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"HS","days":15}}
```

`train-rx-000009` noise=none lang=hinglish source=brand

```
LINE: ecsprin 150 sote samay 30 din
CANDIDATES:
C1 | Ecosprin 150 Tablet | USV Ltd | Aspirin (150mg)
C2 | Shelcal 500 Tablet | Torrent Pharmaceuticals Ltd | Calcium (500mg) + Vitamin D3 (250IU)
C3 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C4 | Crocin Advance 500mg Tablet | GlaxoSmithKline Consumer Healthcare | Paracetamol (500mg)
C5 | Moxikind-CV 625 Tablet | Mankind Pharma Ltd | Amoxycillin (500mg) + Clavulanic Acid (125mg)
C6 | Taxim-O 200 Tablet | Alkem Laboratories Ltd | Cefixime (200mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C1","salts":[{"name":"aspirin","strength":150,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"HS","days":30}}
```

`train-rx-000010` noise=none lang=en source=brand

```
LINE: Vvrn SR 100 1 - 0 - 1 for 30 days
CANDIDATES:
C1 | Voveran SR 100 Tablet | Dr Reddy's Laboratories Ltd | Diclofenac (100mg)
C2 | Glycomet 500 Tablet | USV Ltd | Metformin (500mg)
C3 | Glycomet 500 SR Tablet | USV Ltd | Metformin (500mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C1","salts":[{"name":"diclofenac","strength":100,"unit":"mg"}],"form":"tablet","release":"modified","per":null,"sig":{"freq":"1-0-1","days":30}}
```

`train-rx-000011` noise=none lang=hi-mixed source=brand

```
LINE: CROCIN ADVANCE सोने से पहले
CANDIDATES:
C1 | Crocin Advance 500mg Tablet | GlaxoSmithKline Consumer Healthcare | Paracetamol (500mg)
C2 | Rosuvas 10 Tablet | Sun Pharmaceutical Industries Ltd | Rosuvastatin (10mg)
C3 | Allegra 120mg Tablet | Sanofi India Ltd | Fexofenadine (120mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C1","salts":[{"name":"paracetamol","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"HS","days":null}}
```

`train-rx-000013` noise=none lang=hinglish source=brand

```
LINE: Tab. Ecosprni subah shaam 10 din tak
CANDIDATES:
C1 | Dolo 500 Tablet | Micro Labs Ltd | Paracetamol (500mg)
C2 | Ecosprin 75 Tablet | USV Ltd | Aspirin (75mg)
C3 | Montair LC Tablet | Cipla Ltd | Levocetirizine (5mg) + Montelukast (10mg)
```
```json
{"decision":"resolved","reason":null,"candidate_id":"C2","salts":[{"name":"aspirin","strength":75,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":{"freq":"1-0-1","days":10}}
```

## strip / composition_incomplete

`train-strip-000053` noise=none lang=en source=brand

```
TEXT:
<<<
ROSUVAS 10 TABLET
Each uncoated tablet contains: Rosuvastatin Calcium BP equivalent to Rosuvastatin
Colour: Titanium Dioxide IP
B.No. RQ76213  Mfg. 03/2025  Exp. 03/2027
M.R.P. Rs. 220.00 incl. of all taxes
Marketed by: Sun Pharmaceutical Industries Ltd
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000064` noise=none lang=en source=brand

```
TEXT:
<<<
DOLO 500 TABLET
Each film coated tablet contains: Paracetamol BP
Dosage: As directed by the Physician.
B.No. XH39737  Mfg. 06/2026  Exp. 06/2028
M.R.P. Rs. 15.00 incl. of all taxes
Manufactured by: Micro Labs Ltd
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000082` noise=none lang=en source=ja

```
TEXT:
<<<
M.R.P. Rs. 24.00 incl. of all taxes
Each tablet contains:
Ciprofloxacin Hydrochloride IP equivalent to Ciprofloxacin
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
B.No. LF62401  Mfg. 05/2025  Exp. 05/2027
Excipients q.s.
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000148` noise=none lang=en source=ja

```
TEXT:
<<<
Each tablet contains:
Atorvastatin Calcium IP eq. to Atorvastatin
Colour: Sunset Yellow FCF
Colours: Red Oxide of Iron and Titanium Dioxide IP
B.No. AP92636  Mfg. 02/2024  Exp. 02/2026
M.R.P. Rs. 8.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000188` noise=none lang=en source=brand

```
TEXT:
<<<
CALPOL 500MG TABLET
Each tablet contains: Paracetamol IP
Store below 30°C.
B.No. CQ89987  Mfg. 08/2024  Exp. 08/2026
M.R.P. Rs. 14.00 incl. of all taxes
Marketed by: GlaxoSmithKline Pharmaceuticals Ltd
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000203` noise=none lang=hi-mixed source=brand

```
TEXT:
<<<
Losar 50 Tablet
Each tablet contains:
Losartan Potassium IP equivalent to Losartan
Colour: Sunset Yellow FCF
Dosage: As directed by the Physician.
ठंडी और सूखी जगह पर रखें
B.No. HX22916  Mfg. 07/2025  Exp. 07/2027
M.R.P. Rs. 95.00 incl. of all taxes
Manufactured by: Unichem Laboratories Ltd
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000253` noise=none lang=hi-mixed source=brand

```
TEXT:
<<<
ECOSPRIN 75 TABLET
Excipients q.s.
Each uncoated tablet contains:
Aspirin IP
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
B.No. TN76184  Mfg. 03/2025  Exp. 03/2027
Store in a cool, dry place. Protect from light.
Manufactured by: USV Ltd
ठंडी और सूखी जगह पर रखें
M.R.P. Rs. 5.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000276` noise=none lang=en source=ja

```
TEXT:
<<<
Each tablet contains:
Cholecalciferol IP; Calcium USP 500mg
Colour: Sunset Yellow FCF
B.No. RD83330  Mfg. 10/2026  Exp. 10/2028
M.R.P. Rs. 9.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000291` noise=none lang=en source=brand

```
TEXT:
<<<
Crocin Advance 500mg Tablet
Each film coated tablet contains: Paracetamol BP
Colours: Red Oxide of Iron and Titanium Dioxide IP
Store below 30°C.
B.No. DR85261  Mfg. 01/2024  Exp. 01/2026
M.R.P. Rs. 20.00 incl. of all taxes
Manufactured by: GlaxoSmithKline Consumer Healthcare
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000303` noise=none lang=en source=ja

```
TEXT:
<<<
Each prolonged-release tablet contains:
Metformin Hydrochloride IP equivalent to Metformin
Excipients q.s.
Store below 30°C.
B.No. PA98573  Mfg. 11/2025  Exp. 11/2027
M.R.P. Rs. 10.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"composition_incomplete","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## strip / not_a_medicine

`train-strip-000016` noise=none lang=en source=none

```
TEXT:
<<<
ANAND FLOOR CLEANER
Ingredients: Colour, Hydrochloric Acid 10.5% w/w, Transfluthrin 0.88% w/w, Perfume, Fillers
Best before 3 months from packaging. Pkd. 04/2025
Net Wt. 500 g
M.R.P. Rs. 167.00 incl. of all taxes
Keep away from food and children.
Customer care: 1800-294-3630
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000055` noise=none lang=en source=none

```
TEXT:
<<<
Pahadi Hair Oil
Ingredients: Phenoxyethanol, Cocamidopropyl Betaine, Sodium Laureth Sulfate, Citric Acid, Glycerin
Best before 12 months from packaging. Pkd. 10/2026
M.R.P. Rs. 310.00 incl. of all taxes
Net Vol. 200 ml
For external use only.
Cosmetic Lic. No. C/285
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000285` noise=none lang=hi-mixed source=none

```
TEXT:
<<<
Royal Sandal Soap
M.R.P. Rs. 373.00 incl. of all taxes
ठंडी और सूखी जगह पर रखें
Best before 18 months from packaging. Pkd. 08/2025
Net Vol. 75 ml
Cosmetic Lic. No. C/5933
Ingredients: Coconut Oil, Glycerin, Cocamidopropyl Betaine, Sodium Laureth Sulfate
For external use only.
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000314` noise=none lang=hi-mixed source=none

```
TEXT:
<<<
Utsav Hand Wash
ठंडी और सूखी जगह पर रखें
M.R.P. Rs. 214.00 incl. of all taxes
Best before 3 months from packaging. Pkd. 12/2025
Ingredients: Cocamidopropyl Betaine, Phenoxyethanol, Citric Acid, Fragrance
Net Wt. 150 g
Cosmetic Lic. No. C/1108
For external use only.
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000322` noise=none lang=en source=none

```
TEXT:
<<<
Chandan Sunscreen SPF 30
M.R.P. Rs. 120.00 incl. of all taxes
For external use only.
Ingredients: Sodium Laureth Sulfate, Coconut Oil, Aqua, CI 19140
Best before 12 months from packaging. Pkd. 03/2024
Net Vol. 250 ml
Cosmetic Lic. No. C/5021
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000392` noise=none lang=en source=none

```
TEXT:
<<<
HIMGIRI SANDAL SOAP
For external use only.
Best before 12 months from packaging. Pkd. 05/2024
Cosmetic Lic. No. C/7544
M.R.P. Rs. 286.00 incl. of all taxes
Net Wt. 900 g
Ingredients: Glycerin, Phenoxyethanol, Cocamidopropyl Betaine
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000441` noise=none lang=en source=none

```
TEXT:
<<<
ANAND POHA CHIVDA
Best before 9 months from packaging. Pkd. 05/2026
Energy 231 kcal per 100 g, Protein 5 g
Ingredients: Wheat Flour (62%), Raising Agent (INS 500), Milk Solids 2%
Net Wt. 750 g
FSSAI Lic. No. 77698997026704
M.R.P. Rs. 40.00 incl. of all taxes
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000449` noise=none lang=en source=none

```
TEXT:
<<<
Daily Tomato Ketchup
FSSAI Lic. No. 84961034377542
M.R.P. Rs. 45.00 incl. of all taxes
Energy 458 kcal per 100 g, Protein 14 g
Ingredients: Acidity Regulator (INS 330), Edible Vegetable Oil, Rice Flour, Jaggery
Net Wt. 75 g
Best before 3 months from packaging. Pkd. 06/2024
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000480` noise=none lang=en source=none

```
TEXT:
<<<
HIMGIRI HAIR OIL
M.R.P. Rs. 461.00 incl. of all taxes
Ingredients: Citric Acid, Sodium Laureth Sulfate, Aloe Vera Extract 1%, Phenoxyethanol
Cosmetic Lic. No. C/7741
Best before 12 months from packaging. Pkd. 04/2024
For external use only.
Net Vol. 75 ml
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000485` noise=none lang=hi-mixed source=none

```
TEXT:
<<<
Swad Besan
Best before 18 months from packaging. Pkd. 04/2026
Net Wt. 50 g
Ingredients: Edible Vegetable Oil, Dried Mango, Acidity Regulator (INS 330), Garlic Powder
Energy 238 kcal per 100 g, Protein 8 g
FSSAI Lic. No. 72107449940353
M.R.P. Rs. 330.00 incl. of all taxes
ठंडी और सूखी जगह पर रखें
>>>
```
```json
{"decision":"refuse","reason":"not_a_medicine","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

## strip / resolved

`train-strip-000008` noise=light lang=en source=brand

```
TEXT:
<<<
CALPOL 650MG TABLET
Each film coated tablet contains: Paracetamol U5P 650mg
Colour: Titanium Dioxide IP
B.No. MR80142  Mfg. 03/2024  Exp. 03/2026
M.R.P. Rs. 29.00 incl. of all taxes
Manufactured by: GlaxoSmithKline Pharmaceuticals Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"paracetamol","strength":650,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000017` noise=none lang=en source=brand

```
TEXT:
<<<
CALPOL 500MG TABLET
Each film coated tablet contains:
Paracetamol BP 500 mg
Dosage: As directed by the Physician.
B.No. GY49777  Mfg. 07/2026  Exp. 07/2028
M.R.P. Rs. 14.00 incl. of all taxes
Mfd. by: GlaxoSmithKline Pharmaceuticals Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"paracetamol","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000018` noise=light lang=en source=brand

```
TEXT:
<<<
Pan 40 Tablet
M.R.P. Rs. 150.00 incl. of all taxes
Store below 30°C.
Colours: Red Oxide of Iron and Titanium Dioxide IP
B.No. FP58199  Mfg. 11/2026  Exp. 11/2028
Excipients
q.s.
Each uncoated tablet contains: Pantoprazole USP 40mg
Marketed by: Alkem Laboratories Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"pantoprazole","strength":40,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000019` noise=none lang=hi-mixed source=brand

```
TEXT:
<<<
TELMA 80 TABLET
Each tablet contains: Telmisartan BP 80 mg
Keep out of reach of children.
बच्चों की पहुँच से दूर रखें
B.No. ZG35566  Mfg. 02/2025  Exp. 02/2027
M.R.P. Rs. 190.00 incl. of all taxes
Marketed by: Glenmark Pharmaceuticals Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"telmisartan","strength":80,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000020` noise=medium lang=en source=brand

```
TEXT:
<<<
OMEZ 20 CAPSULE
Each hard gelatin capsule contains:
Omeprazole BP 2OMG
Dosage: As directed by the Physician.
B.No. TJ89887  Mfg. 06/2024  Exp. 06/2026
M.R.P. Rs. 60.00 incl. of
all taxes
Manufactured by: Dr Reddy's Laboratories Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"omeprazole","strength":20,"unit":"mg"}],"form":"capsule","release":"plain","per":null,"sig":null}
```

`train-strip-000022` noise=medium lang=en source=ja

```
TEXT:
<<<
Each tablet contalns: Paracetamol IP 500MG
Dosage: As directcd by the Physician.
Store below 30°C.
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
B.No. EN97701  Mfg.
01/2025  Exp. 01/2027
M.R.P. Rs. 6.00 incl. of a1l taxes
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"paracetamol","strength":500,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000024` noise=light lang=hi-mixed source=brand

```
TEXT:
<<<
MOXIKIND-CV 625 TABLET
Each film coated tablet contains:
Clavulanic Acid IP 125 mg; Amoxycillin Trihydrate IP eq. to Amoxicillin 500mg, Benzyl Alcohol IP 1% w/w (as preservatlve)
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription of a Registered Medical Practitioner.
Colour: Sunset Yellow FCF
Store below 30°C.
खुराक: चिकित्सक के निर्देशानुसार
B.No. NQ56068  Mfg. 09/2024  Exp. 09/2026
M.R.P. Rs. 180.00 incl. of all taxcs
Mfd. by: Mankind Pharma Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"amoxicillin","strength":500,"unit":"mg"},{"name":"clavulanic acid","strength":125,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000025` noise=light lang=en source=ja

```
TEXT:
<<<
Oral Suspension
Each 5 ml contains: Paracetamol
IP 125 mg, Sodium Benzoate IP 0.1% w/v (as preservative)
In a flavoured syrupy basc q.s.
SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold
by retail without the prescription of a Registered Medical Practitioner.
B.No. GP42756  Mfg. 02/2025  Exp. 02/2027
M.R.P. Rs. 12.00 inc1. of all taxcs
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"paracetamol","strength":125,"unit":"mg"}],"form":"suspension","release":"plain","per":"5 ml","sig":null}
```

`train-strip-000026` noise=light lang=en source=brand

```
TEXT:
<<<
PAN 40 TABLET
Colours: Red Oxide of Iron and Titanium Dioxide IP
Mfd. by: Alkem Laboratories Ltd
Colour: Sunset Yellow FCF
Dosagc: As directed by the Physician.
M.R.P. Rs. 150.00 incl. of all taxes
Each film coatcd tablet contains: Pantoprazole USP 4O mg
B.No. ER92951  Mfg. 09/2024  Exp. 09/2026
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"pantoprazole","strength":40,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

`train-strip-000029` noise=light lang=en source=brand

```
TEXT:
<<<
LOSAR 50 TABLET
Each uncoated tablet contains:
Losartan
Potassium IP Eq. to Losartan 50 mg
Colour: Sunset Yellow FCF
Store below 30°C.
B.No. XW94313  Mfg. 08/2024  Exp. 08/2026
M.R.P. Rs. 95.00 incl. of a1l taxes
Mfd. by:
Unichem Laboratories Ltd
>>>
```
```json
{"decision":"resolved","reason":null,"candidate_id":null,"salts":[{"name":"losartan","strength":50,"unit":"mg"}],"form":"tablet","release":"plain","per":null,"sig":null}
```

## strip / unreadable

`train-strip-000106` noise=smudged lang=en source=brand

```
TEXT:
<<<
▒~LPOL 500MG ▒A~LET
Ea▒h unco#?ed tabl#t ?ontai▒s: ▒arace~amol ?P #?# ##
Colour: Su~?▒t Yellow FCF
#x▒ipient# q.s.
B.No. KF▒##73  M#g. 03/2026  ?xp. 0▒/20▒8
▒.R.P. Rs. ▒4.00 #ncl. of all taxes
Ma▒uf#ct#r?d ~y: Gla#oSmithKli~e P#arm~ceuti~a▒s ?td
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000147` noise=smudged lang=hi-mixed source=brand

```
TEXT:
<<<
A#▒eg## ▒80m▒ T#bl~t
E#?h t▒blet c~nta#ns:
?e?▒fen#?~~e Hydroc~▒~r▒de USP Eq. t? #ex▒f▒n▒d~#e ?▒~ #G, Benzyl Alco#ol ~P ?% w/w (as p▒eserva▒iv?)
Co?o▒r: Ti#ani▒m Di~xide #P
#?्?ों की प?ुँच से दूर रखें
B.▒o. F#9▒285  Mfg. ▒2/#02#  Ex#. 12/2026
M.R.P. Rs. 250.00 ~▒cl. o# all ?axes
M~d. by: Sano?i India L?d
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000170` noise=smudged lang=en source=brand

```
TEXT:
<<<
Vov#r▒~ S▒ ~00 ~able~
E?#h #ustain?d re#ea▒e ta~▒e? conta?ns: Dicl~fe▒a# S?d#?m BP ▒q. ▒o Dicl▒#enac ▒~# #G
?o~▒#r#: Re▒ O~ide ~? Iron and #i#an~um Dioxide ?#
~#sage: As d~rected ▒y the Phys~ci▒#.
B.No. FK61▒?9  ?fg. 06/20#4  Ex#. 0~/~026
M.R.?. R▒. ▒5▒.00 incl. of a▒▒ ta~es
M#d. b#: ~? Reddy's Laboratori?# Lt#
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000172` noise=smudged lang=en source=brand

```
TEXT:
<<<
Ca#p#l ??0m▒ Tablet
Each film c▒ated ta?let c▒nt▒ins:
Paracetamol ?P ~#~ MG
D?sa~e: As directe▒ b# t▒e Physi#i~▒.
Co?▒ur: S?nse▒ Y~llo~ FC~
B.No. NX32852  Mf?. ~2/2025  E#p. ~#/20?7
M.R.P. ▒#. 1#.00 incl. ?▒ a▒l ~#xes
Mfd. by: Glaxo▒mit▒?line Phar##▒eutical# Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000202` noise=smudged lang=en source=brand

```
TEXT:
<<<
Dol? 500 Tabl#t
E▒ch fil~ coa#ed tab▒et c?nt▒in#:
Parace?amol ~P ~.▒ g?
SC▒E?ULE H P?ESCRIP??ON D#UG - CAU▒ION: ▒o? ~o b? so▒d b~ retail wi#h#ut th? prescrip▒io? ~f a Regi~tered M~dical ▒▒acti▒ioner.
B.?o. WR67738  ▒▒g. 10/2026  Exp. 10/20#8
M.R.P. Rs. 1#.00 ▒n#l. of ▒ll ta?▒s
Manufact▒red b▒: ~icro Labs Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000208` noise=smudged lang=hi-mixed source=ja

```
TEXT:
<<<
Each ?il▒ ~oa?e~ ta??#~ contain▒: Telmi~▒rt~n U▒P ~▒#?
M.R.~. R~. 20.00 inc▒. #f ▒ll ta▒?s
Keep #ut of ~▒a▒h of child#▒n.
Colours: Re~ Ox~d▒ ▒f Ir▒n and Tita#ium ▒ioxid▒ ?#
B.No. ~▒93#53  Mf?. 05/#02?  Exp. 0?/20▒7
#~cip?en~s q.s.
▒ु▒ाक: चिकित्सक के नि▒्देशानुसार
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000292` noise=smudged lang=en source=brand

```
TEXT:
<<<
O▒acet 10mg T~blet
~.N?. J?8▒4?  ##~. 1▒/20?5  ~xp. ?0/2027
?ach tab▒et contai#s:
▒etir#zine H▒drochlo?ide I? #q. to C#~iriz?n~ ▒~ mg
M▒d. by: Cip#a Ltd
Dosag▒: As direct▒d by #?e Physician.
M.R.?. Rs. 18.#? incl. #f ▒ll t???s
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000299` noise=smudged lang=en source=brand

```
TEXT:
<<<
RANT▒C ~~0 ?ABL▒T
Each t#blet c#nta???: Ran#tidin? Hyd?ochloride #P e?. to Ra?itidine ?▒~ mg
Ke▒p o?t ▒f r?ach of children.
Colo▒r: Sunset Y?ll#w FCF
S▒~re ?elow 30°C.
~.No. C#43~38  Mfg. 10/2?26  Exp. 1?/#02#
M.R.P. R?. 40.00 in??. o# all taxes
Manufactu?ed ▒#: J B #h~mic?~s ?▒d ~h▒r#ac~uticals Ltd
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000336` noise=smudged lang=en source=brand

```
TEXT:
<<<
?K?CET 1▒MG T#BL?T
E~c# ▒nco▒ted tab~et cont#~ns:
▒?tiri#ine IP ~? mg
?▒l?u▒s: #e# O?#de of Iron an~ T~ta▒iu▒ Dio▒ide IP
C~l▒u#: Su?set Yellow FCF
SC▒E#?LE H PRESCR#PTION D?U~ - CAU▒ION: ?ot ?o be ~old #y retail ~ithout ?h▒ pr~sc#?#▒ion of ~ Reg#s?ered ~~d?ca# Pra~▒itioner.
B.~o. LX886#9  ▒f~. 07/2026  Ex▒. 07/20#8
M.▒.?. ?s. 18.#0 incl. o# al~ taxes
?##~?#ed by: Cipl▒ Lt~
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```

`train-strip-000345` noise=smudged lang=en source=brand

```
TEXT:
<<<
?oxiki~d-▒▒ 625 ▒abl▒t
E??h film coated tablet contains: Amo~ici?lin USP ??▒mg; Clavula#ic Acid IP #~▒ m#
C~lour: Titan?#m ▒iox#?# IP
C?l~urs: R## O~id~ ▒f Iron ~n~ Tit?▒ium #?oxide IP
B.No. XN~~212  Mfg. 0?/2#?6  Exp. 04/2028
#.R.P. Rs. 180.00 #n?▒. of #l# taxes
#fd. by: Man#ind Pharma L?▒
>>>
```
```json
{"decision":"refuse","reason":"unreadable","candidate_id":null,"salts":[],"form":null,"release":null,"per":null,"sig":null}
```
