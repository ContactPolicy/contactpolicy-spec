# Getting started with ContactPolicy

ContactPolicy lets an organisation publish its preferences for commercial approaches in a machine-readable document. The project is an open draft initiated by Kirpeit Solutions.

## For an organisation

1. Decide which contact channels and topics you accept or decline. Identify the precise destination for each accepted route.
2. Prepare the complete JSON document using the [example](contactpolicy.json) and [schema](contactpolicy.schema.json). Set the domain and dates for your organisation.
3. Publish it over HTTPS at /contactpolicy.json on your registrable domain, or declare an alternate same-domain URL in a meta element in the homepage head as described in the [discovery rules](README.md#publish).
4. Open the URL in a private browser window and check it with a reader. Recheck after changes and cache updates.

A WordPress publisher is available separately. A policy is publicly readable, so exclude private information.

## For an application developer

Use the [reader contract](README.md#reader-contract) and the shared fixtures. Select a library from the [implementation resources](README.md#implementation-resources). The readers return discovery status and trace. A found document requires full validation against the schema and semantic rules before its content can be evaluated.

The current reference evaluator accepts original response bytes, a root domain, a UTC time, a channel, a topic and an exact destination. A topic not excluded is not automatically accepted. A route must match. No central hosted API is specified.

## Limits

A preference conveys the publisher's stated wishes. It does not establish the publisher's identity or automatically meet the legal conditions for marketing. Laws and outcomes differ by jurisdiction. A missing, inaccessible or expired document leaves the current preference unknown. The standard cannot prevent unwanted contact.
