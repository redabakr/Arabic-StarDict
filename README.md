# Arabic StarDict Dictionaries for Boox

8 classical Arabic–Arabic dictionaries in **StarDict** format, ready to use in the built-in Dictionary app of **Boox** e-readers (Go, Note, Tab, Palma, Page…).

معاجم عربية تراثية بصيغة StarDict جاهزة للاستخدام على أجهزة Boox.

| Folder | Dictionary | Author | Entries |
|---|---|---|---|
| `lisan_al_arab` | لسان العرب | ابن منظور | 9,206 |
| `taj_al_arus` | تاج العروس من جواهر القاموس | الزبيدي | 10,658 |
| `qamus_muhit` | القاموس المحيط | الفيروزآبادي | 6,326 |
| `sihah` | الصحاح في اللغة | الجوهري | 4,772 |
| `al_ayn` | العين | الخليل بن أحمد الفراهيدي | 5,771 |
| `asas_al_balagha` | أساس البلاغة | الزمخشري | 3,713 |
| `misbah_munir` | المصباح المنير | الفيومي | 2,938 |
| `mughrib` | المغرب في ترتيب المعرب | المطرزي | 2,312 |

---

## How to install on Boox (step by step)

### Step 1 — Download

Download **[Arabic_StarDict.zip](https://github.com/redabakr/Arabic-StarDict/releases/latest/download/Arabic_StarDict.zip)** (about 33 MB) from the [latest release](https://github.com/redabakr/Arabic-StarDict/releases/latest).
Then unzip it on your computer. Inside you will find one folder per dictionary.

> You don't need all 8. If space is tight, start with `lisan_al_arab` and `qamus_muhit`.

### Step 2 — Connect your Boox to the computer

Plug the Boox into your computer with a USB cable.
On the Boox, choose **"USB transfer" / "File transfer"** when it asks.

- **Windows:** the Boox appears in *This PC*.
- **Mac:** install [Android File Transfer](https://www.android.com/filetransfer/) or [OpenMTP](https://openmtp.ganeshrvel.com/) to see the Boox storage.

*No cable? You can also use **BooxDrop** (Boox's Wi-Fi transfer) and upload into the `dict` folder.*

### Step 3 — Copy the folders into `dict`

Open the Boox storage. At the top level you will find a folder named **`dict`**
(if it doesn't exist, create it — all lowercase).

Copy the dictionary **folders** (not just the files inside) into it, like this:

```
Boox storage
└── dict
    ├── lisan_al_arab
    │   ├── lisan_al_arab.ifo
    │   ├── lisan_al_arab.idx
    │   ├── lisan_al_arab.dict
    │   └── lisan_al_arab.syn
    ├── qamus_muhit
    │   └── ...
    └── ...
```

Each folder must keep all 4 files (`.ifo`, `.idx`, `.dict`, `.syn`).

### Step 4 — Enable the dictionaries on the Boox

1. Unplug the cable.
2. Open the **Dictionary** app on the Boox (from the Apps screen).
3. Tap the **settings / dictionary list** icon.
4. Turn on the Arabic dictionaries you copied, and drag them to the top of the list if you want them shown first.

### Step 5 — Use it while reading

In NeoReader (or any book), **long-press an Arabic word** → the dictionary popup appears.
Swipe or tap between dictionaries to see each one's entry.

---

## Tips

- **Entries are organised by root** (e.g. كتب، علم), like the printed dictionaries.
- Thousands of **derived words** are also searchable, with or without diacritics (تشكيل), and with or without و / ف / ال in front. So tapping *والكتاب* or *الكاتب* opens the entry for **كتب**.
- If a word isn't found (e.g. a conjugated verb like *يعلمون*), open the Dictionary app and **type the root** (علم).
- Nothing showing up? Check that each folder sits directly inside `dict` and contains all 4 files, then restart the Boox.

---

## Source & license

The dictionary texts come from the dataset **"Ten dictionaries for Arabic language"** by Nisrean Thalji & Zeyad Thalji, Mendeley Data V3, [doi:10.17632/gxr3j4tdk5.3](https://doi.org/10.17632/gxr3j4tdk5.3), licensed **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**.

Changes: converted to StarDict, duplicate entries merged per root, and derived words added as lookup synonyms. These files are shared under the same CC BY 4.0 license.

To rebuild the dictionaries from the original CSV files:

```bash
python3 build_stardict.py <folder_with_csv_files> <output_folder>
```
