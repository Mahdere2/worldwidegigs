# Changelog

## Version 1.0.0

Released 20 December 2026.

1. Open source contributor system added: contribution guide, code of conduct, security policy, issue templates and pull request template.
2. Continuous integration added for listing validation, the full test suite and browser script syntax.
3. Scheduled listing freshness workflow added so stale listings fail loudly.
4. Validator hardened: duplicate detection ignores trailing slashes, apply links must be HTTPS with no embedded credentials, aggregator subdomains are rejected, logo paths must stay local, unsafe logo artwork is rejected and unknown listing fields fail.
5. Browser script now only renders local logo files.
6. Board state at release: 202 checked listings, 64 Nigeria eligible, 38 worldwide, 100 eligibility not confirmed, 45 disclosed referral links and 157 direct apply links.
7. Test suite: 28 tests passing.
