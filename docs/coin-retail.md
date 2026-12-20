# Removable LIR2032 cells from Amazon US

**December 19, 2026 · Retail and datasheet check.** The best traceable loose-cell candidate is the **EEMB LIR2032H four-pack, ASIN B08HRY4QRL**. Its capacity warrants further study. I found no matched Amazon US cell with a manufacturer rating that covers the collar's modeled peak currents. The holder, external charger and assembled collar remain unqualified.

## What was listed

| Amazon US lead | Identity and snapshot | Disposition |
| --- | --- | --- |
| [EEMB B08HRY4QRL](https://www.amazon.com/dp/B08HRY4QRL) | The indexed Amazon US page pairs this ASIN with model LIR2032H, 3.7 V, 70 mAh, four loose cells. Its cached product card showed $10.39 for four and one pack left, with an October delivery date. | **Current stock and price unknown.** Use $10.39 only as an old budget reference. The [indexed item details](https://device.report/eemb/lir2032h) abbreviate one part-number field to LIR2032. Require the H suffix and 70 mAh marking on receipt. |
| [CT-ENERGY B08LN21K5Y](https://www.amazon.com/dp/B08LN21K5Y) | A [third-party catalog record](https://device.report/ct-energy/lir2032) reports LIR2032, 40 mAh and six cells. I could not verify the Amazon US page, price, stock, or a matching manufacturer pulse specification. | Secondary lead only. Do not transfer the EEMB limits or assume equivalence to a CT-ENERGY H model. |

## What EEMB documents

[EEMB's product page](https://www.eemb.com/product-11) identifies the H version as high capacity. Its [LIR2032H specification ZJQM-RD-SPC-H0346, April 19, 2019, pp. 3–5](https://eemb.oss-accelerate.aliyuncs.com/uploads/20230323/c78122539901620bb2589815c08bc231.pdf#page=3) gives the following values.

- The bare cell is Ø20.0 mm maximum and 3.2 +0.2 mm thick. Allow **3.4 mm** before contacts, insulation and retention. Weight is 3.15 g. Nominal voltage is 3.7 V. Capacity is 70 mAh nominal and 65 mAh minimum.
- At 25 °C the standard charge test uses 0.2C (14 mA) to 4.20 V, then constant voltage to below 0.05C (3.5 mA). The fast test uses 1C (70 mA). Both discharge tests stop at 2.75 V. The discharge graph on p. 5 shows 0.2C, 0.5C and 1C. The highest documented test is 70 mA. No explicit allowable pulse duration, repetition rate, peak discharge rating or guaranteed loaded voltage above that current appears in this specification.
- The Amazon 14 mA field coincides with the standard test current. Neither that field nor the 1C curve establishes a maximum safe pulse current. A separate charger must support the exact cell's charge profile and termination at this scale. Never put a primary CR2032 in that charger.

## Consequence for the collar

Using the [power study](power.md) assumptions of 3.0 V loaded and 80% active conversion efficiency, ordinary low-power +14 dBm TX is about 39.4 mA. Receiver startup reaches **82.09 mA** on the 1.8 V option or **132.09 mA** on the 3.0 V baseline. High-power radio operation alone reaches **133.59 mA** at +14 dBm or **172.09 mA** at +22 dBm. Even the lower receiver startup estimate exceeds the highest documented EEMB discharge test. The actual startup pulse width remains unknown.

Applying the study's 70% usable-energy assumption to the minimum capacity gives approximately **168 mWh** (65 mAh × 3.7 V × 0.70). This is a planning estimate. It cannot establish operation through voltage sag, cold starts or the difference between the datasheet's 2.75 V endpoint and the model's 3.0 V loaded assumption.

Separate charging still leaves discharge protection, short-circuit protection, reverse insertion, contact resistance, sealing and secure retention to resolve. The bare cell already exceeds the original Ø13.40 mm opening. Keep loose cells inaccessible to children and animals. Confirm pulse limits with the manufacturer or bound the actual cell demand inside documented conditions before cell testing. Start with a current-limited supply and measure startup time, minimum rail voltage, repeated resets and transmit overlap.
