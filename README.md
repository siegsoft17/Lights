# Great Lakes lights at night

A web page plus a handful of data files. There is nothing to install and no paid service.

## Put it online (free)

1. Sign in at github.com and create a **public** repository, for example `lights`.
2. Choose *Add file > Upload files* and drag in everything from this folder. The `.github` folder must go too. It can be hidden on a Mac: press Cmd+Shift+. to see it. If it does not upload, choose *Add file > Create new file*, name it `.github/workflows/update-lights.yml`, and paste that file's text in.
3. *Settings > Pages*: deploy from branch `main`, folder `/ (root)`. The page appears at `https://YOURNAME.github.io/lights/`.
4. *Actions > Update light list > Run workflow*. This replaces the preview list with the full one. It then runs every day by itself. GitHub pauses scheduled runs in a repository with no activity for 60 days and emails you a button to resume.

## Use Cloudflare for the address (optional)

Do steps 1, 2 and 4 above, then let Cloudflare serve the page in place of step 3:

1. In the Cloudflare dashboard, create a Pages project (or a Worker with static files) and connect it to the GitHub repository.
2. Leave the build command empty and set the output folder to `/`.
3. Under custom domains, add an address such as `lights.siegsoft.com`.

Each daily light list update on GitHub then republishes the site by itself. Menu names may differ a little, because Cloudflare changes its dashboard often.

## Put it on the Wix site

In the Wix editor choose *Add Elements > Embed Code > Embed a Site*, paste the page's address, and stretch the frame to full width and about 750 px tall.

## Add photos

Put web-size JPEGs (about 1200 px wide) in `images/`, then list them in `data/photos.json` by Light List number. Historical lights use the name instead of a number:

    {
      "17720": {"src": "images/st-helena.jpg", "caption": "St. Helena Island Light, 2019"},
      "Old Mackinac Point Light": {"src": "images/old-mackinac-1931.jpg", "caption": "About 1931"}
    }

Photos in a public repository are visible to everyone, so add only those GLLKA may publish.

## Historical lists

`data/1931.json` holds lights transcribed from the 1931 Light List. In each row `x` is longitude, `y` latitude, `h` height in feet, `r` the miles seen, `cp` candlepower and `seq` the exact timing ("W6 24 R6 24" is white 6 seconds, dark 24, red 6, dark 24). `ok` is 0 when the position needs checking. Visitors can also open their own table with the *Lists* button.

## Radio room (1931)

`data/radio1931.json` holds the 36 radiobeacons from pages 255 to 259 of the 1931 Light List: light number (`n`), frequency in kilocycles (`kc`), power class (`p`), signal (`code`), seconds on out of each 180 (`on`), and `df` for stations whose radio and fog signals were timed together for distance. `turn` is which of three turns a station takes on a shared frequency. The list does not give it, so it was chosen to keep stations that share a turn far apart. How far each beacon is heard (120 nautical miles for B, 70 for C) is also an estimate.

The lesson steps are the `STEP` list in `index.html`, and the practice areas are `LAKES`.

The narrated walkthrough is the `WALK` list (captions and lengths) and `SCENE` list (what moves) in `index.html`. Its recordings are `audio/walk-01.mp3` to `walk-16.mp3`, one per caption, made with the Kokoro text-to-speech model (Apache 2.0 license). It says "Ludington" wrongly by itself, so that word is given to it as sounds: lˈʌdɪŋtən. If you change a caption, its recording must be made again. To use a person's voice, replace the files under the same names and update each length `s` in `WALK`.

## Radar and racons

Racons are radar beacons that answer a ship's radar with a Morse letter. U.S. ones are read from the Coast Guard's remarks ("RACON: O"), so they stay current with the daily update. Canadian ones are in `data/racons.json`, which `tools/import_canada.py` writes from the annex of the Canadian list. The radar screen (`paint` and `scope` in `index.html`) is a simulation for the present day only. The reply follows Recommendation ITU-R M.824; its 2.5-mile length and the 30 seconds on, 15 off are typical figures, as are all shore and buoy echoes.

## Old charts

`data/charts.json` lists scanned charts that can be laid over the map, and `charts/` holds their images, cut into tiles. They come from https://historicalcharts.noaa.gov/, and each is fitted to its own printed latitude and longitude lines. Later entries in the list are drawn on top, so put the more detailed charts last. `min` and `max` are the zooms between which a chart is shown.

- `great-lakes-1929`: general chart of all the lakes, 1:1,200,000. A backdrop, good to roughly half a mile, and not used to place any lights.
- `straits-1932`: Straits of Mackinac. Checked against 17 known lighthouses, typically off by about 50 m, and 176 m at most.
- `lake-michigan-north-1931`: northern Lake Michigan and Green Bay. Checked against 16 known lighthouses, typically off by about 75 m, and 150 m at most. The scan is black and white; a warm paper tint was added.
- `lake-superior-west-1935`: Duluth to the Apostle Islands. Checked against 16 known lighthouses, typically off by about 30 m, and 100 m at most.
- `duluth-superior-1936`: Duluth-Superior Harbor, in detail. Shifted by up to about 40 m so that seven lights still standing today fall on their surveyed positions; other points checked were within about 35 m.
- `duluth-superior-1926`: the same harbor, corrected to June 1926, with each light named. Shifted the same way, by up to about 25 m. It is shown first; the 1936 chart can be chosen instead.

`set` groups charts of the same place, so that turning one on turns the others off. `off` starts a chart turned off. In 1931 positions, lights last rebuilt by 1926 follow the 1926 chart and later ones the 1936 chart.

## Buoys

The 1931 buoys are drawn from "Types of Buoys", U.S. Lighthouse Service, March 1928 (https://hdl.loc.gov/loc.pnp/ppmsca.50584). In `data/1931.json`, `bt` is the model (sizes are in `BUOY` in `index.html`), matched by light height, lens size, and bell or whistle. `bf` says how sure the match is: 1 matches, 2 probably close, 3 typical shape only. Colors come from `structure`. `sb` marks buoys that had a spare spar buoy beside them.

## Fog signals

In `data/1931.json`, `fog` is the description and `fs` the pattern: "diaphone 2 2 2 24" is a 2-second blast, 2 silent, a 2-second blast, 24 silent. A bell stroke is written as 0. Present-day horn patterns are read from the Coast Guards' own remarks, so they stay current. The page makes the sounds itself. The diaphone (`DIA` in `index.html`) uses overtones measured from recordings of four stations; no recording is included. How far each kind carries is an estimate, set by `HEAR` in `index.html`.

## Caretaker groups and Terry Pepper's histories

`data/links.json` is kept by hand, keyed by the lighthouse's name in GLLKA's list:

    "Round Island":{"terry":"huron/roundisland/","groups":[["Round Island Lighthouse Preservation Society","http://roundislandlightmichigan.com/"]]}

`groups` lists only organizations that look after that particular lighthouse. `terry` is the page address on terrypepper.com after `/lights/`; the site opens the Internet Archive's saved copy. An address ending in `*` opens the Archive's list of saved pages for that lighthouse. The page links to his work and does not copy it.

## Shoreline and harbors

`data/shore.json` holds the lakes as one outline plus islands. It is made once, not daily. The four harbors listed under Sources follow NOAA's harbor charts, so a ship can be steered into them. Others follow the general shoreline, which is usually within about 250 m of the charted one.

NOAA's charts can be queried at https://encdirect.noaa.gov/arcgis/rest/services/encdirect (harbor service, layer 233 is land).

## Unlit lighthouses and missing flash patterns

`data/lighthouses.json` is kept by hand and comes from GLLKA's own lighthouse list. It has three parts:

- `fill`: lights whose flash pattern the Coast Guard leaves blank, such as McGulpin Point. A pattern here is used only while the official one is blank.
- `dark`: lighthouses with no light today, drawn as small squares. If one is relit, delete its line.
- `names`: GLLKA's names, so a search for "Beaver Island Harbor" finds the Coast Guard's "St. James Light".

## Canadian lights

`data/canada.json` comes from the Canadian Coast Guard's *List of Lights, Inland Waters* PDF. Canada corrects it monthly at most, so refresh it by hand once or twice a year: download the complete volume from https://www.notmar.gc.ca/list-lights, then run `pip install pdfplumber` and `python tools/import_canada.py iwvolumee.pdf`. The credit under *Lists* is a condition of the licence, so please keep it.

## Sources

Lights: U.S. Coast Guard Light List and Canadian Coast Guard List of Lights. Shoreline: the Great Lakes polygon from the `glatos` project (Great Lakes Acoustic Telemetry Observation System, GPL-2), with NOAA electronic chart (ENC) outlines laid over it at Cheboygan, Mackinaw City, St. Ignace and Mackinac Island. Mackinac Bridge position: NOAA ENC. 1932 chart: U.S. Lake Survey, from NOAA's Historical Map and Chart Collection. Not for navigation.
