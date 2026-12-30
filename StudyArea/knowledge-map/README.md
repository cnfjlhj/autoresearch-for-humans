# StudyArea knowledge relations

The original append-only relation tool has been moved here from the companion blog tooling, with local storage as the default. It supports the existing five relation kinds: same-question, complementary, contrast, follow-up, method-comparison.

```sh
node knowledge-map/knowledge-relations.mjs suggest --query="your question"
node knowledge-map/knowledge-relations.mjs register --id=example --title="A reading" --summary="A mechanism worth revisiting"
node knowledge-map/knowledge-relations.mjs show --id=example
```

Run within StudyArea or use the full script path. Register and link only with permission; the register example writes a local record. The store starts absent/empty, is ignored by Git, and can be redirected with STUDYAREA_KNOWLEDGE_STORE or --store=. Suggestions use lexical associations and are leads, not established relations; read the material and qualify the connection.

Public projection is optional and requires an explicit separate compatible blog root (--blog-root= or STUDYAREA_BLOG_ROOT). It uses the original verified-public-snapshot and evidence-locator checks. It is not a generic blog deployment system. No publication is implied by a local relation or an export.

The original merge/prune maintenance utilities are included. They preview by default; use --apply only after reviewing the exact local store and obtaining permission.
