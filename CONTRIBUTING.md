# Contributing to WorldwideGigs

Thank you for helping keep remote work listings honest and current. Contributions should be real, tested and plain about limits. Small focused changes are welcome, and first time contributors are especially welcome.

## Ways to contribute

1. Report a listing that has closed, changed pay or changed eligibility.
2. Add a verified listing from the hiring platform itself.
3. Improve search, filters, sorting or accessibility.
4. Add a platform logo you have the right to share.
5. Add tests for validation rules and failure cases.
6. Improve documentation.

Look for issues labelled `good first issue` or `help wanted`. Comment before starting large work so effort is not duplicated.

## Local setup

```bash
git clone https://github.com/Sharif899/worldwidegigs
cd worldwidegigs
python3 -m http.server
```

Open the local address printed in your terminal. There is no build step, no framework and no package install. Never commit secrets, private account details or personal application data.

## Listing quality rules

Every listing is checked on the hiring platform before it is added. A listing change must follow these rules:

1. Link to the hiring platform itself. Aggregator links are not accepted.
2. Show pay exactly as the platform states it. Write nothing where pay is not stated.
3. Show country eligibility exactly as the platform states it. Where Nigeria or worldwide eligibility is not confirmed, say so plainly instead of guessing.
4. Set the checked date to the day you verified the listing on the platform.
5. Keep visible copy free of hyphens and dashes. Write ranges with the word to, for example $30 to $60 per hour.
6. Never add your own referral link. The only referral link allowed is the known WorldwideGigs micro1 referral link, and the validator enforces this. Every other listing must be a direct apply link with no referral parameter.
7. Do not copy listing text from a source whose licence forbids reuse. Summarise in your own words.
8. Remove or update a listing when it closes. A stale listing helps nobody.

## Tests

Run the full check before opening a pull request:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
node --check app.js
node --test tests/search.test.js
```

The validator checks required fields, HTTPS apply links, duplicate links, checked date freshness, closing dates, pay presence against pay band, local logo files, safe logo artwork and referral link ownership. Continuous integration runs the same tests plus a dated validation run, and a scheduled workflow fails when listings go stale.

Add or update tests for every behaviour change. State the exact test result in the pull request.

## Pull request standard

1. Keep one concern per pull request.
2. Explain the problem, the change and the evidence.
3. For listing changes, link the hiring platform page you checked and state the date you checked it.
4. Include tests and documentation where behaviour changes.
5. State honest limits. Do not claim users, traffic, placements or earnings without measured evidence.
6. Keep generated files and local data out of the change.

## Review promise

The maintainer will review for listing accuracy, eligibility honesty, security, accessibility and clarity. A request for changes is part of keeping the board trustworthy, not a rejection of the contributor. Merged contributors are credited in release notes.
