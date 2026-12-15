# Fresh Search Filter v1.1.0

Approved reusable UI contract (initial Ema implementation; production acceptance pending).
One search/filter field, optional suggestion dropdown, full results in the normal list.
- From two characters: debounce 250 ms, cancel previous requests, ignore stale responses. No AI.
- Enter, Search or Show all submits the actual filter and returns full paginated results, not just suggestions. Preserve query/scope and show count, no results, partial coverage and errors. Clear restores original list.
- Scope and permissions are enforced server-side for suggestions and list, not by client filtering. Never leak inaccessible data. Use literal text, bound parameters, and same-origin links; CSRF for POST.
- Keep ordinary row actions, sorting, selected scope and responsive layout. Do not mix background unfiltered refresh into a filtered list. Reset selections on filter change. Keyboard: Enter submits; Esc closes suggestions; ArrowDown moves focus to first suggestion.
- Suggestions use only fast indexed fields. Full confirmed search MUST query the authoritative source when it supports search; local cache is a performance layer, not a coverage boundary. See source contract below.
- Each adapter defines fields: Ema mail sender/recipient/subject/body, tasks title/description/status, CRM contacts name/email/company/phone, projects name/description, Eda invoices numbers/partner/amount/description, Linda posts text/channel/status, Viki product SKU/name/description/category. Domain-specific permissions and normalized search semantics remain in the adapter.

## Integration
Copy the versioned JS/CSS unchanged; styles can use app CSS variables. Include as deferred JS. Render a real GET form with server list filtering as progressive enhancement. Example:
```html
<form class="fresh-search" data-fresh-search data-suggest-url="/search/suggest" data-csrf="SERVER_CSRF" method="get" action="/items">
  <input type="hidden" name="scope" value="42" data-search-scope="number">
  <input type="search" name="q" value="" maxlength="160" autocomplete="off" aria-label="Hledat" aria-controls="search-results" aria-expanded="false">
  <button type="submit">Hledat</button>
  <div id="search-results" class="fresh-search-panel" data-search-panel hidden>
    <div class="fresh-search-status" data-search-status role="status" aria-live="polite"></div>
    <div class="fresh-search-items" data-search-items></div>
    <button type="submit">Zobrazit všechny výsledky</button>
  </div>
</form>
```
Suggestions POST JSON {q, scope?}; respond {results:[{title,subtitle?,meta?,url}],has_more?}. Only same-origin links. Full filter GET q/scope/page; server renders ordinary list, count and pagination. Add clear link preserving scope. Prefer accent-insensitive matching where supported; never claim if not implemented.
Acceptance: rapid typing, cancel stale, empty/failed suggestions, enter/show all, pagination, clear, mobile, keyboard, unauthorized item, special characters, row actions and partial results. Treat deployment and live verification as distinct from CI.
Source: Ema PR #122. Reuse this standard in subsequent implementations instead of writing new dropdowns.


## Source-backed search and filtering (v1.1.0)
The UI assets remain backward compatible with v1.0.0. A source adapter is required for every external data source; do not copy the entire source to make search work.
- Fast suggestions may use a permission-scoped cache; never claim coverage of the source. Full search (Enter/button) sends literal query, scope, filters, sort and page/cursor to the authoritative API. Validate the returned scope and enforce current access rights for every call. Provider tokens stay on the backend; no cross-tenant shared private token for ordinary accounts.
- Return source identity, verification/fetch time where available, result count from the source, loaded count, next cursor/page, partial flag and actionable error. If unavailable, explicitly label cached fallback, including its timestamp/coverage; do not present cache count as source count or claim zero results from a failed request.
- Fetch necessary metadata in bounded batches; preserve source IDs, version and row actions. No writes or AI calls during search. Avoid unbounded requests; respect provider rate limits, timeouts, pagination caps and concurrency; do not call remote search on every keystroke. Narrow query when provider cap is reached.
- GitHub Issues: repository scoped to authorized project; search titles and body plus exact issue number, open/closed state; GitHub Issues API (not only last snapshot). Exclude PRs, independently verify repository; do not equate Issue state and Projects v2 status. Render normal result rows, clear returns Kanban. Use current authorized reader; private source requires approved credentials. Source search index can lag. GitHub Search API exposes up to 1000 hits; mark partial results. Local suggestions from current snapshot; provider failure falls back to visibly labeled snapshot.
- Ema: IMAP UID SEARCH in current or explicitly selected folders, fetch matching header batches even outside local index, distinguish actual remote counts from locally indexed count. No full MIME persistence. Respect UIDVALIDITY; do not include Trash by default.
- Eda/Linda/Viki: use their actual data adapters (accounting source, social planner/API, product catalog/WooCommerce). Do not advertise integration until implemented and tested.
Acceptance: seed a result absent from cache; full source search must find it. Test scopes, ACL, query escaping, invalid provider result, pagination, source failure, partial/cap and correct counts. Keep previous UI keyboard and mobile tests.
