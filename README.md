# WorldwideGigs

WorldwideGigs is a verified remote jobs board for AI and software work. It lists roles from Mercor, micro1, Turing, Begun and other hiring platforms, with pay, country eligibility, checked date and apply link type shown plainly.

**Live: [worldwidegigs.vercel.app](https://worldwidegigs.vercel.app)**

## What it lists

136 checked listings at the 16 December 2026 update. Every card shows the title, platform, pay where stated, category, eligibility, checked date and whether the apply link is a referral link or a direct apply link. Referral links may earn WorldwideGigs a reward at no extra cost to the applicant. Direct apply links carry no referral reward.

When a platform does not confirm Nigeria or worldwide eligibility, the card says eligibility is not confirmed instead of guessing. Roles can fill or close without notice, so confirm details on the hiring platform before applying.

## Run it

This is a plain static site with no build step and no frameworks. Serve the folder over HTTP and open index.html:

```text
python3 -m http.server
```

## Validate listings

```text
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

Validation checks required fields, HTTPS apply links, duplicate links, checked date freshness, pay band consistency, logo files and referral link ownership. Only the known WorldwideGigs micro1 referral link may be marked as a referral link. Every other listing must be direct.

## How it is built

* `index.html` is the page.
* `styles.css` is all of the styling.
* `app.js` renders listings and runs search, filters and sorting.
* `data/jobs.json` holds every listing.
* `assets/logos/` holds local platform logos where available.
* `scripts/validate.py` protects listing quality.
* `tests/` holds validation tests.

## Deploy

The site deploys as a static site on Vercel. A custom domain can be pointed at the deployment when ready.

## License

MIT. See [LICENSE](LICENSE).
