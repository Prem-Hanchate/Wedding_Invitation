# Guest Best Wishes data

The website reads its guest wishes from `data/wishes.json`. The original Excel workbook is kept local and is not included in this repository. When `data/Best wedding wishes form all.xlsx` is present beside `wishes.json`, the sync script reads the active worksheet's `Name` and `Message` columns in row order and regenerates the JSON. Each valid row becomes one wish, with a sequential ID. Rows missing either a name or a message are skipped and reported. Without the workbook, the sync command preserves the committed JSON.

Run a one-time sync:

```powershell
npm run wishes:sync
```

To keep the JSON updated as you edit and save your local workbook (save it as `data/Best wedding wishes form all.xlsx`), run this in a separate terminal while the Astro dev server is running:

```powershell
npm run wishes:watch
```

The browser refreshes through Astro when the generated JSON changes. Stop the watcher with `Ctrl+C`. The `dev` and `build` commands also sync the workbook once before starting/building.

The sync script requires Python 3 and `openpyxl` (`python -m pip install openpyxl`) when you use the Excel sync/watch commands.
