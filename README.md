# ContactPolicy · Discovery 0.3 / Document 0.1

An independent draft initiated by Kirpeit Solutions. A public statement of commercial contact preferences. No central registration required. No registration as an Internet standard is implied. Discovery 0.3 makes the root domain authoritative for all subdomains. Document fields remain at 0.1.

## Why ContactPolicy exists

Businesses are increasingly exposed to unsolicited sales calls and messages. Some welcome relevant commercial offers, while others want to limit interruptions or rule out particular subjects. Sales teams often cannot determine those wishes before making contact, and legal rules differ by country, channel and recipient.

ContactPolicy is an open, machine-readable format for an organisation to **express its wishes about commercial contact**. An operator can publish the channels and topics for which it welcomes approaches, indicate preferred routes, and decline channels or subjects. It can update its policy as those wishes change.

The goal is broad adoption across industries and countries. A standard location, a metadata reference and shared libraries can make the operator's published statement discoverable by people and software. ContactPolicy is an independent draft. It has not been registered as a formal internet standard.

## How both sides benefit

- **Organisations** can publish their wishes once, change them when needed, and point senders to their policy when an approach conflicts with it.
- **Sales and business development teams** can discover suitable routes and subjects, avoid clearly excluded approaches and explain how they checked a policy.
- **Developers** can integrate a common document format and discovery procedure into websites, sales tools and compliance workflows.

ContactPolicy communicates the operator's stated preferences. It cannot enforce them or prevent all unwanted messages. A record that a policy existed may support an assessment of a dispute, but the applicable law and evidence determine the outcome.

## What a published policy means

A policy is the operator's statement for the period and scope expressed in its fields. An organisation can welcome commercial proposals on a specified route and subject, or decline them. Publishing a policy does not mean the organisation welcomes every offer. In document version 0.1, an `accepted` channel must have an explicit route with the matching topic and destination. An excluded topic is declined across channels. An omitted topic, an unspecified channel, a missing policy or an inaccessible file leaves the relevant preference unknown. An organisation without a policy retains all rights provided by applicable law.

A sender should read the current document, check the exact topic, channel and destination, and respect exclusions. If a sender contacts an organisation contrary to its published wishes, those wishes can help explain the objection. ContactPolicy itself does not create an enforcement authority or decide liability.

## Contact preferences and the law

Laws vary by jurisdiction and can impose conditions on commercial contact regardless of a published preference. ContactPolicy is a technical means of expressing wishes. Whether an `accepted` entry also satisfies a particular legal requirement for consent depends on its wording, context, recipient, sender and applicable law. The standard does not make that determination.

For example, [Germany's UWG section 7](https://www.gesetze-im-internet.de/uwg_2004/__7.html) generally requires prior express consent for electronic advertising, subject to a specified existing-customer exception. Advertising calls to consumers require prior express consent, while calls to other market participants require at least presumed consent. A relevant product or an unlisted topic alone does not establish either kind of consent. This is an educational overview, not a country-by-country legal assessment.

Start with the [practical guide](GETTING-STARTED.md) and review the [project changelog](CHANGELOG.md).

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

## Reader interfaces and integration

The current draft defines discovery URLs on the publishing website. It does not define a central ContactPolicy API or a hosted endpoint for checking third-party businesses.

| Purpose | URL or interface |
| --- | --- |
| Initial document request | `GET https://example.org/contactpolicy.json` |
| Homepage metadata fallback | `GET https://example.org/`, then inspect `<head>` |
| Alternative document | The valid URL declared in `<meta name="contact-policy" ...>` |
| Semantic evaluation | Python `evaluate(raw, host, now, channel, topic, destination)` |

For example, a website may publish the file at `https://example.org/blog/contact-policy.json` and declare `/blog/contact-policy.json` in its root homepage metadata. A reader first tries the canonical root path. It checks the declared path only when the homepage fallback is reached and the target satisfies the discovery rules.

Use a reader to locate the JSON and inspect its status. `found_unvalidated` means the envelope was recognised. It is not a full schema or semantic validation. The Python evaluator additionally checks the original bytes and evaluates the exact route. Consult the individual repository for installation, supported runtime, custom transport and tests.

### PHP

```php
require 'Reader.php';
$result = ContactPolicy\Reader::read('example.org');
echo $result['status'];
```

### Python

```python
from contactpolicy import read
result = read("example.org")
print(result["status"])
```

### JavaScript on Node.js

```javascript
import { read } from "./index.js";
const result = await read("example.org");
console.log(result.status);
```

### Rust

```rust
fn main() {
    let result = contactpolicy::read("example.org").unwrap();
    println!("{}", result["status"]);
}
```

These examples perform discovery. A full check must also consider document validity, exact route matching and the law that applies to the intended message. Preserve the original response bytes if later verification is needed. The current trace is not an independently signed receipt.

## Implementation resources

- [PHP reader](https://github.com/ContactPolicy/contactpolicy-php)
- [Python reader and semantic evaluator](https://github.com/ContactPolicy/contactpolicy-python)
- [Rust reader](https://github.com/ContactPolicy/contactpolicy-rust)
- [Node.js reader](https://github.com/ContactPolicy/contactpolicy-js)
- WordPress publisher is maintained separately.

The test fixtures support consistent discovery behaviour across implementations. Contributions are welcome through issues and pull requests. Preserve existing field meanings and update the fixtures when proposing a protocol change.

## Project and licensing

ContactPolicy was initiated by Kirpeit Solutions. The repository's [LICENSE](LICENSE) contains the current software license and copyright notice. The bundled Public Suffix List has separate Mozilla Public License 2.0 terms.
