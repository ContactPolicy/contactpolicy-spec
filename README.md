# ContactPolicy · Discovery 0.3 / Document 0.1

An independent draft initiated by Kirpeit Solutions. A public statement of commercial contact preferences. No central registration required. No registration as an Internet standard is implied. Discovery 0.3 makes the root domain authoritative for all subdomains. Document fields remain at 0.1.

## Why ContactPolicy exists

Businesses receive supplier, sales and partnership requests through many channels. ContactPolicy gives a website operator a structured way to publish which channels and topics they want to use for commercial approaches. Applications can locate the document and display its contents alongside their own checks.

A policy is public. It can express preferences and specific requests. It does not prove ownership, guarantee that information is current, or automatically give a sender legal permission to contact anyone. A missing document means the preferences are unknown.

## At a glance

1. The operator publishes a JSON document and optionally points to it from the homepage.
2. A reader finds the registrable domain, tries its root document and, if necessary, checks the homepage metadata.
3. The reader records what it observed and checks the document envelope.
4. An application validates the original bytes against the schema and semantic rules before using the contents.

The release bundle is 0.4.0. The discovery protocol is 0.3 and the JSON document version is 0.1. These numbers describe different parts of the project.

## Example

The following abbreviated example illustrates the idea. See [contactpolicy.json](contactpolicy.json) for a complete document matching the draft.

```json
{
  "version": "0.1",
  "domain": "example.org",
  "channels": {
    "email": "declined",
    "supplier_portal": "accepted"
  },
  "preferred": ["supplier_portal"]
}
```

The example above omits required fields and is not valid as a complete document. The full document also defines validity, routes, topics and directory settings.

## Document fields

| Field | Meaning |
| --- | --- |
| version | Document format version, currently 0.1 |
| domain | Registrable domain, expressed in lowercase ASCII |
| revision | Positive integer incremented when the document changes |
| valid_from, valid_until | UTC validity interval |
| channels | Contact state for email, phone, LinkedIn and supplier portal |
| preferred | Accepted channels highlighted as preferred |
| interests | General subject interests, not a request or permission |
| excluded_topics | Topics the operator excludes |
| routes | Explicit combinations of destination, channel and topics |
| requests | Specific opportunities, each with a route, status and deadline |
| directory | Preferences for cooperating directories |

A preferred route is a preference, not a separate grant of consent. Check the specific channel, route and topic. Treat contradictory or expired data as inconclusive.

## Root domain

The root domain is the registrable domain according to the [Public Suffix List](https://publicsuffix.org/), ICANN and private section: example.org for www.example.org, example.co.jp for shop.example.co.jp. One document applies to the root domain and every name below it. Its domain field contains the root domain. It may be stored on any subdomain, but it counts only if it can be found starting from the root domain. Each package bundles a compact copy of the list (public_suffixes.txt, Mozilla Public License 2.0). Refresh it with every release. A name that is itself a public suffix is used unchanged.

## Publish

Serve UTF-8 JSON without a BOM, using HTTPS, HTTP 200 and application/json, ideally at **https://ROOT/contactpolicy.json** (case-sensitive). Start with [the example](contactpolicy.json), replace all example values, especially dates, host and destinations. Provide an uncompressed response to clients that do not advertise compression. Avoid personal data. The file is public even when directory listing is disabled.

The root server may redirect this address to another HTTPS address inside the root domain, for example from example.org to www.example.org. If neither a file nor a redirect exists there, return 404 or 410. The homepage of the root domain MUST then have one static declaration directly in its HTML head. Repeat the same declaration on all subpages when possible. Publishing it even for the root file is recommended. The canonical machine name is contact-policy.

    <head>
      <meta name="contact-policy" content="/company/preferences.json">
    </head>

A fully qualified URL such as https://example.org/company/preferences.json is also valid. The target must be on the root domain or one of its subdomains, lowercase and HTTPS. Root-relative values refer to the host that finally delivered the homepage. Path components use ASCII letters, digits, hyphens or underscores. The last component adds .json. No ports, credentials, queries, fragments, path traversal, external hosts, JavaScript injection or base-relative paths. Optional HTTP headers cannot replace the meta element in this version. No file-name guessing or crawling. Root takes priority even over contradictory homepage hints.

## Reader contract

1. Input is a DNS name or HTTP(S) website URL. Strip the path. Normalize host to lowercase. Use only HTTPS on 443. Reject malformed hosts, literal IPs and credentials. Reduce the host to its root domain. Pilot transports use public IPv4 and require valid TLS. Bound the body to 65,536 bytes for JSON and 1,048,576 for HTML. Use well-formed HTML with explicit head and body. Parser recovery on malformed HTML is outside interoperability guarantees.
   Redirects (301, 302, 303, 307, 308): follow at most three per address, only to the root domain or its subdomains. Request http targets with https. Accept absolute and root-relative Location values. Any other redirect ends the request with its own status code. Check the IP address of every host. Record every hop in the trace.
2. GET /contactpolicy.json on the root domain first. For HTTP 200 stop and decode the envelope. No homepage request follows a 200, even a soft 404 HTML error. Exception: if redirects lead to a path that does not end in .json, the server forwards everything to a page. Treat this as 404. Oversize bodies and network failures count as transport failure (code 0).
3. Otherwise GET /. If unsuccessful return unavailable. Inspect direct children of head, ignoring the body. Trim whitespace, match meta name case-insensitively, resolve root-relative targets. Collapse identical URLs. Multiple distinct targets yield conflict. Any single disallowed target yields invalid_link. No hint yields not_found after 404/410, otherwise unavailable. No DNS requests to linked third parties.
4. Fetch a different valid target once. If the URL was already requested or the fetch fails, return linked_unavailable with link. A 200 response goes through envelope decoding. At most three addresses with three redirects each.
5. Envelope decoding expects a JSON object, domain equal to the root domain, channels object and non-null version. Failure yields invalid_document. Other versions yield unsupported_version. Otherwise return found_unvalidated. No reader can authorize marketing. Duplicate keys must be rejected at full validation. Never reconstruct raw bytes from the decoded object.
6. Results contain status, policy or null, link or null, trace and legal_consent set to not_assessed. Trace records URL, transport code, observed_at (local Unix seconds upon receipt) and SHA-256 of body bytes for nonzero codes. Capture original response bytes via a custom transport for independent checks. A trace is not a signed receipt, proof of past availability or a trusted timestamp.

## Full validation and meaning

Validate original bytes with [schema](contactpolicy.schema.json) AND [reference semantics](reference.py) before evaluating any request. Run python -m pip install 'jsonschema>=4.18,<5' then python -m unittest. The reader test suite uses [ordered fixtures](cases.json). Test both status and request order. Version fixtures together with the protocol. The PHP, Python, Rust and Node packages each include an identical snapshot. Change the canonical tests here first.

- domain is the lowercase ASCII root domain. Increment revision on edits. UTC timestamps with seconds, inclusive start and exclusive expiry. An expired or future document must not be used as a current preference.
- declined rejects a commercial channel. unspecified makes no statement. accepted covers only explicit route, topic and destination combinations. preferred highlights accepted channels only. An accepted channel must have a route. Interests alone do not solicit offers. Exclusions override interest and conflict with matching positive rules, which invalidates the document.
- Mailboxes and supplier portal pages may be on the root domain or any subdomain, for example buy@example.org, buy@tokyo.example.org or https://buy.example.org/offers. Other registrable domains are not allowed.
- Routes and requests have distinct IDs within each collection. No fuzzy matches or wildcard permissions. A request uses its route's topic and expires by policy expiry. Only open requests before deadline are active. closed and withdrawn are inactive. Route availability and active demand are distinct.
- directory.list controls indexing by cooperating directories. Additional flags cover publication of interests and requests. These flags cannot prevent third parties copying public information.
- The reference returns route_match, no_match, outside_window or declined, or raises on invalid input. It does not verify domain ownership, legal consent or current availability. Treat any invalid, conflicting or unsupported data as inconclusive.

## When a declared file is missing

Suggested UI text in German

> Auf der Startseite wurde ein Verweis gefunden. Das Ziel war bei dieser Prüfung nicht abrufbar. Frühere Inhalte und aktuelle Kontaktwünsche sind unbekannt. Prüfe die Website später erneut. Nutze für eine Rückfrage nur einen unabhängig zulässigen Weg.

Log homepage and target separately, including failure code. Do not prescribe a sales call or email, infer consent from silence, or reuse a previous policy as current. If the operator controls the site, suggest checking URL, HTTP status and caches. For German law see [§ 7 UWG](https://www.gesetze-im-internet.de/uwg_2004/__7.html).

## Deployment

Use isolated outbound networks, connection and job deadlines, rate limits, and separate tenant storage for hosted use. These clients are for individual lookups. No retries, persistence, signatures or tracking. Public service deployment requires additional infrastructure. Invalid input raises an error. Transport failures are intentionally coarse. Use signed reports separately.

## Implementation resources

- [PHP reader](https://github.com/ContactPolicy/contactpolicy-php)
- [Python reader and semantic evaluator](https://github.com/ContactPolicy/contactpolicy-python)
- [Rust reader](https://github.com/ContactPolicy/contactpolicy-rust)
- [Node.js reader](https://github.com/ContactPolicy/contactpolicy-js)
- WordPress publisher is maintained separately.

The test fixtures support consistent discovery behaviour across implementations. Contributions are welcome through issues and pull requests. Preserve existing field meanings and update the fixtures when proposing a protocol change.

## Project and licensing

ContactPolicy was initiated by Kirpeit Solutions. The repository's [LICENSE](LICENSE) contains the current software license and copyright notice. The bundled Public Suffix List has separate Mozilla Public License 2.0 terms.
