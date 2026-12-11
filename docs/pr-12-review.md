# Review of upstream PR #12

Reviewed on 2026-12-11 against `ee37878` fetched from
`kungbernard/istore-ha` pull request 12. Baseline: upstream `c8b6de7`.

Source: https://github.com/kungbernard/istore-ha/pull/12

## Decision

Do not merge the complete rewrite into the first installation repair release.
Retain the upstream MIT licence, integration domain, config-entry version and
entity identifiers. Release 1.1.1 fixes packaging and setup labels while retaining
the original token-based setup. PR #12's login helpers are a useful starting point
for a separately tested authentication update.

## Findings

1. **Timer writes can overwrite unrelated settings.** In
   `api.py:async_write_timer_settings`, missing times become `00:00`, missing
   enable flags become `0`, and missing mode becomes `DEFAULT_WORK_MODE`. A
   partially populated measurement response can therefore change both timers
   and the work mode when changing just one setting. Reject incomplete or invalid
   snapshots and serialize timer read/modify/write operations before adoption.
2. **Tank capacity can be mistaken for the refrigerant number.**
   `__init__.py:_parse_tank_volume` takes the first numeric match in the model name.
   `R290-270L` returns 290 rather than 270; `R290` alone also returns 290. This
   affects the derived hot-water and shower-time estimates. Prefer explicit
   capacity attributes or a number followed by a capacity unit; do not treat R290
   as litres. Add regression tests for those examples.
3. **Licence is absent from the PR tree.** Compared with current upstream, the
   branch has no `LICENSE`. Preserve the original MIT notice when incorporating
   code, along with attribution to the community contributors.
4. **Failed setup can leave an HTTP session open.** `async_setup_entry` constructs
   the API client and calls the first coordinator refresh; `close()` runs only
   during normal unload. If first refresh or platform setup fails, clean up the
   session before allowing Home Assistant to retry.
5. **Existing entries cannot migrate.** The version-2 migration always returns
   false and requires deletion/recreation. Username/password changes should use
   a deliberate migration or reauthentication flow. Several sensor unique IDs
   also change, risking duplicate/orphan entities on upgrade.
6. **Reauthentication can switch the selected device.** Discovery chooses the
   first organisation, first matching site, and first water heater. Reauth then
   replaces `mdm_id` with that result. On accounts with more than one heater,
   preserve and validate the selected ID rather than silently switching it.
7. **Control response validation is incomplete.** `set_onoff` and
   `set_timers_batch` validate the JSON code but do not reject all failing HTTP
   statuses before parsing the JSON. Their exceptions can include complete
   response bodies. Validate both status and application code, and log only
   redacted summaries.

## Useful work to carry forward

- RSA-OAEP login helpers and automatic token renewal.
- Authentication lock, typed exceptions and bounded request timeouts.
- Timer batch writes once incomplete-data and concurrency handling are fixed.
- Options and native time/select entities after migration coverage is added.

## Validation limits and follow-up

The PR's tests replace Home Assistant modules with mocks. They are useful unit
coverage but do not establish compatibility with the live config-flow framework,
entry migration, session cleanup, or HTTP-401 retry behaviour. The PR review here
is a source review; its suite has not been used as evidence that the rewrite is
ready for deployment.

Before adopting login changes, test rejected credentials, expired tokens,
simultaneous 401s, multiple devices, unavailable cloud responses and failed setup.
Then verify setup and read-only temperatures on Home Assistant 2026.12.2 before
testing controls on the physical heater. No live heater commands were issued
during this review.
