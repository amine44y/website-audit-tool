# Website Audit Report

**Source:** `examples/sample.html`  
**Overall score:** **91/100**

## Category scores

| Category | Score |
|---|---:|
| Accessibility | 86/100 |
| Content | 88/100 |
| Performance | 100/100 |
| SEO | 96/100 |

## Page summary

- Title: Atlas Kitchen Storage | Practical Home Organizers (49 characters)
- Meta description: 152 characters
- Language: en
- Canonical: https://example.com/kitchen-storage
- Headings: 5
- Images: 2 (1 missing alt text)
- Links: 7
- Visible words: 114
- HTML size: 2.3 KB

## Checks

| Status | Category | Check | Points | Finding |
|---|---|---|---:|---|
| PASS | SEO | Title tag | 12/12 | Title is 49 characters, within the recommended 30–60 range. |
| PASS | SEO | Meta description | 10/10 | Meta description is 152 characters, within the recommended 120–160 range. |
| PASS | Content | Single H1 | 8/8 | Exactly one non-empty H1 was found. |
| PASS | Accessibility | Heading hierarchy | 7/7 | 5 headings follow a logical hierarchy. |
| WARN | Accessibility | Image alt text | 4.5/9 | 1 of 2 images are missing alt text. Examples: images/spice-rack.jpg. |
| WARN | Content | Links and anchors | 6/8 | 7 links found; broken anchors: #missing-section. |
| PASS | Accessibility | Descriptive link text | 5/5 | Links have descriptive text or accessible labels. |
| PASS | Accessibility | Responsive viewport | 6/6 | A responsive viewport meta tag is present. |
| PASS | Accessibility | Document language | 5/5 | Document language is declared as 'en'. |
| PASS | SEO | Canonical URL | 6/6 | Canonical URL is declared: https://example.com/kitchen-storage. |
| WARN | SEO | Open Graph metadata | 5.2/7 | Missing Open Graph fields: og:image. |
| PASS | SEO | Robots meta | 5/5 | No restrictive robots meta tag was found. |
| PASS | Performance | HTML page size | 6/6 | HTML document is 2.3 KB. |

## Prioritized recommendations

1. **Medium — Image alt text (Accessibility):** Add concise alt text to informative images; use empty alt only for decorative images.
2. **Low — Links and anchors (Content):** Fix empty/placeholder links and point anchors to existing element IDs.
3. **Low — Open Graph metadata (SEO):** Add the missing Open Graph fields for reliable social previews.

## Scope note

This is a single-page static HTML audit. It does not crawl the site, execute JavaScript, check external link destinations, or replace browser-based accessibility and performance testing.
