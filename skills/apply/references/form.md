# The form

Read 30 December 2026. It is a Gravity Forms page with three tabs: Ιδιώτες (form 9), Ελεύθεροι Επαγγελματίες (form 10), Εταιρείες (form 11).

## Open it

1. Reject the optional cookies («Απόρριψη όλων των cookies»). A second banner can appear.
2. Tick «Ενημερώθηκα» once the user has agreed. The form stays hidden until then.
3. Click the right tab. The freelancer and company forms take a moment to load.

## Fill it

`scripts/fill_form.js` defines two functions. Run the whole file in the page, followed by a call. It checks every label before writing, so if the site changes it reports `CHANGED` and writes nothing to that field.

```js
await epassFill({
  type: 'private',            // private | freelancer | company
  firstName: 'ΜΑΡΙΑ', lastName: 'ΠΑΠΑΔΟΠΟΥΛΟΥ', fatherName: 'ΓΕΩΡΓΙΟΣ',
  job: 'ΙΔΙΩΤΙΚΟΣ ΥΠΑΛΛΗΛΟΣ', // must exist in the list
  region: 'Νομός Αττικής', city: 'Δήμος Αθηναίων', zip: '10431', street: 'ΠΑΤΗΣΙΩΝ', number: '1',
  phone: '2100000000', mobile: '6900000000', email: 'maria@example.com',
  plate: 'ΑΒΕ1234', category: 2,
  delivery: 'courier'         // courier | boxnow
})
```

Company: use `company`, `representative` and `contact` instead of the three name fields.
Different delivery address: add `ship: { region, city, zip, street, number, email }`.

The result has one line per field: `ok`, `CHANGED` (label is different, do it by hand after looking), `NO OPTION` (with close matches from the list), `MISSING` (you gave no value) or `EMPTY` (the page did not keep the value). Fix those, then run `epassStatus('private')`, which lists every required field that is still empty and the files attached. ΑΔΤ and ΑΦΜ should be the only ones left. The function never touches them. «Κατάσταση Αίτησης» is for the operator, leave it alone.

If page scripts are not available, fill the fields one by one in the order shown on the page.

## How to write things

- Greek capital letters, exactly as on the documents. Latin only if the document has no Greek.
- Phones have 10 digits, without +30.
- Plate without spaces or dashes: ΑΒΕ1234.
- For Attica, «Πόλη» is the municipality: «Δήμος Αθηναίων», not «Αθήνα». Pick it after the prefecture.
- «Επάγγελμα» is a fixed list. If theirs is missing, offer the closest ones, or «ΑΛΛΟ».

## Vehicle category

| Category | Vehicle | First top-up |
|---|---|---|
| 1 | Motorcycle. Gets a card, for lanes with a cashier only on Attiki Odos | 5 € |
| 2 | Private car, also with a small trailer or roof rack | 10 € |
| 3 | Van or light commercial, under 2.70 m high | 10 € |
| 4 | Car with caravan, camper, minibus under 15 seats | 10 € |
| 5 | Truck over 2.70 m with 2 or 3 axles, large bus | 30 € |
| 6 | Truck over 2.70 m with 4 or more axles | 40 € |

Official picture: https://www.naodos.gr/wp-content/uploads/2025/04/Pinakas_oximaton.svg

More than one vehicle: the vehicle block repeats. Fill the first, then add the others by hand and check each has its own registration file.

## BOX NOW

Choosing it shows «Επιλέξτε θυρίδα BoxNow», which opens a map. Let the user pick the locker there. The locker ID then fills in by itself, and `epassStatus` stops listing the locker as empty.

## Files

| Document | Private | Freelancer | Company |
|---|---|---|---|
| Registration | field_9_78 | field_10_31 | field_11_32 |
| Identity | field_9_103 | field_10_52 | field_11_53 |
| ΑΦΜ and address | field_9_82 | field_10_45 | field_11_46 |
| Proof of business | | field_10_49 | |
| Proof of representative | | | field_11_52 |

Find the file input inside that field and give it the file with the browser's upload tool. Do not click «Select files»: that opens a system window you cannot use.

- Upload refused because of the path? Copy the file to the session's temporary folder, with a simple Latin name, and upload that copy.
- Wait until the field shows the file name and 100%.
- If uploads do not work at all, the user picks the files. Give them the folder and the exact file name for each field.
