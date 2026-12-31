# Great Lakes lights at night

A web page plus four data files. There is nothing to install and no paid service.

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

## Canadian lights

`data/canada.json` comes from the Canadian Coast Guard's *List of Lights, Inland Waters* PDF. Canada corrects it monthly at most, so refresh it by hand once or twice a year: download the complete volume from https://www.notmar.gc.ca/list-lights, then run `pip install pdfplumber` and `python tools/import_canada.py iwvolumee.pdf`. The credit under *Lists* is a condition of the licence, so please keep it.

## Sources

Lights: U.S. Coast Guard Light List and Canadian Coast Guard List of Lights. Shoreline: GSHHG (Wessel and Smith), LGPL. Not for navigation.
