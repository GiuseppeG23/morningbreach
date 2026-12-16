# Daily hack summary

A website with a daily plain-language summary of newly reported hacks. The reports are written by an AI agent and aren't reviewed by a person, so check the linked sources before acting on them.

## How it works

- `reports/YYYY-MM-DD.json` holds one day's report. `index.html`, `style.css` and `app.js` turn it into the page.
- `check_reports.py` checks every report and rebuilds `reports/index.json`, the list of past reports. Run it before publishing:

  ```bash
  python3 check_reports.py
  ```

- To preview the site, run this in the folder and open http://localhost:8421:

  ```bash
  python3 -m http.server 8421 --bind 127.0.0.1
  ```

## Rules for reports

- At most 8 stories, each with an `https` link to its source.
- Every story is `Confirmed` (by the victim, product maker or an authority) or `Reported` (by researchers or journalists). Claims made only by attackers are left out.
- If most news sources can't be opened, publish a `notice` with `top` set to `null` instead of a weak report.

## Credits

Styled with values from the [Helsinki Design System](https://github.com/City-of-Helsinki/helsinki-design-system), copyright (c) 2023 City of Helsinki, MIT License. This site isn't run by or connected to the City of Helsinki.
