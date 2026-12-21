# WorldwideGigs

[![CI status](https://github.com/Sharif899/worldwidegigs/actions/workflows/ci.yml/badge.svg)](https://github.com/Sharif899/worldwidegigs/actions/workflows/ci.yml)

WorldwideGigs is a verified remote jobs board for AI and software work. It lists roles from Mercor, micro1, Turing, Begun and other hiring platforms, with pay, country eligibility, checked date and apply link type shown plainly.

**Live: [worldwidegigs.vercel.app](https://worldwidegigs.vercel.app)**

## What it lists

215 checked listings at the 21 December 2026 update: 73 Nigeria eligible, 39 worldwide and 103 where eligibility is not confirmed. Every card shows the title, platform, pay where stated, category, eligibility, checked date and whether the apply link is a referral link or a direct apply link. 47 cards carry the known WorldwideGigs micro1 referral link and may earn WorldwideGigs a reward at no extra cost to the applicant. 168 cards are direct apply links with no referral reward.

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
node --check app.js
```

Validation checks required fields, HTTPS apply links, duplicate links, checked date freshness, closing dates, pay presence against pay band, local logo files, safe logo artwork and referral link ownership. Only the known WorldwideGigs micro1 referral link may be marked as a referral link. Every other listing must be direct, with no referral parameter of any kind.

## Proof for contributors

Contributors can verify every claim on this page from the repository itself:

1. Listing counts come from `data/jobs.json` and are rechecked by the validator on every run.
2. The test suite holds 28 tests covering referral ownership, duplicate links, stale listings, closing dates, unsafe links, logo paths, page wiring, script escaping and contributor files.
3. Continuous integration runs the validator, the full test suite and a syntax check on every push and pull request.
4. A scheduled freshness workflow fails when listings go stale, so silence cannot hide an old board.
5. Eligibility is shown as the hiring platform states it. The 103 listings marked not confirmed are an honest limit, not a guess dressed as a fact.
6. Referral disclosure is enforced by code, not by trust. A pull request that adds any other referral link fails validation.

Start with an issue labelled `good first issue` or `help wanted` at https://github.com/Sharif899/worldwidegigs/issues, then read [CONTRIBUTING.md](CONTRIBUTING.md) for listing quality, test and pull request standards. Please follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and report vulnerabilities privately under [SECURITY.md](SECURITY.md). Merged contributors are credited in release notes.

## How it is built

* `index.html` is the page.
* `styles.css` is all of the styling.
* `app.js` renders listings and runs search, filters and sorting. Listing text is escaped before rendering, apply links must be HTTPS and logos must be local files.
* `data/jobs.json` holds every listing.
* `assets/logos/` holds local platform logos where available.
* `scripts/validate.py` protects listing quality.
* `tests/` holds validation and site tests.
* `.github/` holds issue templates, the pull request template and the workflows.

## Deploy

The site deploys as a static site on Vercel. A custom domain can be pointed at the deployment when ready.

## Licence

MIT. See [LICENSE](LICENSE).

## Star And Help Keep Listings Honest

WorldwideGigs lists 215 live AI roles with Nigeria eligible, worldwide and eligibility not confirmed labels shown plainly. If it saved you time, star the repo. If you spot a wrong eligibility label, open an issue with the employer line that proves the correct label. Honest labels are the product.

