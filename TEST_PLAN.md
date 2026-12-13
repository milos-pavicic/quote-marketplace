# Test plan

Small things like error messages, sorting and form validation get tested as each feature is built. This plan covers what's left.

## What I'd test next, and why

- **A new quote arriving while the homeowner accepts another one.** It should get "Project is closed". Only two accepts at once are tested today, and this is the same race from the installer's side.
- **An installer editing a quote while the homeowner accepts it.** The accepted price must not change, and the UI should not allow the edit. A price changing after acceptance would break trust in the marketplace.
- **An installer sending fields they can't change,** like `{"status": "accepted"}` in a quote edit. They should be ignored. It's the easiest way to cheat by calling the API directly.

## Flows that deserve an end-to-end test

These go through both roles and the whole stack. I'd write them in Cypress and run them on every merge request:

- **The deal:** homeowner posts a project, two installers quote, the homeowner accepts one. The winner sees the street address, the other installer sees "Declined".
- **Quote lifecycle:** installer submits a quote, edits it, then withdraws it. The homeowner no longer sees it.
- **Access by role:** a homeowner can't open installer pages, and the other way round.
- **Session ends mid-task:** the session expires while accepting or withdrawing. The user lands on the login page and nothing is half-saved.

## By hand before a release

Things the automated tests don't catch:

- Migrations run cleanly on a copy of production data.
- The cookie is only sent over HTTPS (`COOKIE_SECURE=true`).
- The main pages work in Chrome, Safari and Firefox, and on a phone.
- Two tabs with different users or roles behave sensibly.
- No errors in the browser console or the backend logs after a click-through.
