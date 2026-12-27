# Harvard Kennedy School | Associate Director, Stewardship | Work sample v2.9

Narissara Khomkhai · Requisition 004691SR · proposed fictional work sample, not an official Harvard document.
Baseline: December 26, 2026; revision: December 27, 2026.

## Start here

- **index.html** is the complete, offline working exhibit. Open in a modern desktop browser. It embeds the five downloadable companion files and both photographic concepts; no external library, server or video file is required.
- Select **Process & SOP** to open the lifecycle control map, or scroll below the opening KPIs. Seven stages show actual synthetic records, owners, prerequisites, acceptance gates and linked working exhibits. Three separate lanes handle recognition, privacy/corrections and fiscal close. **Open SOP playbook** gives all eight procedures in trigger order with handoffs, step diagrams, detailed records, timing and escalation.
- Use **Full index** to search every exhibit (207 entries); six primary sections and 19 posting duties remain. Select a role and purpose to view synthetic record scope. What-if controls never record an actual approval.
- The seven illustrated introductory chapters and complete original transcript remain. No video, media player, upload control or MP4 is included.
- The two-page executive brief is the primary print artifact for a hiring committee. Platform printing produces the larger comprehensive duty packet, and printing an open exhibit produces that exhibit.

## Companion materials

- HKS_Stewardship_Brief.pdf: version 2.9 two-page decision brief.
- HKS_Stewardship_Records.xlsx: frozen opening synthetic records; live changes require an export.
- HKS_Stewardship_Email_Playbook.md: 18 full fictional drafts; contextual drafts update within the work sample.
- career-profile.html: candidate experience and qualifications; verify the stated evidence and gaps before use.
- sample-leadership-reports.pdf: static leadership-report reference.
- JD-coverage.csv, qualification-evidence.csv, verified-sources.csv, evidence-register.json, data-dictionary.csv: source, data and job-duty discipline.
- sample-data.json and mail-content.json: baseline synthetic data.

## Reproduction and QA

- Run python build.py to recreate the standalone HTML from source-baseline.html, app.js, styles and local assets. No network is needed.
- Run node tests/core-smoke.cjs > tests/revised.json to traverse the actual exhibit functions and discover routes.
- Run node tests/interaction-smoke.cjs > tests/interactions.json for independent model/behavior assertions.
- Run python tests/static-check.py > tests/static-check.json to check structural and asset identity, reconciliation and previous-route preservation.
- Run python tests/webkit-smoke.py to use a real installed WebKitGTK 4.1 browser with a working GTK display; tests rendered layouts, real hash navigation, DOM click and keyboard focus behavior, downloads and native print-to-file. A standard authenticated X/Wayland session is required, with GTK Print to File backend and Poppler. The evidence JSON captures exact results. This is an engineering test, not a candidate-facing page.
- QA.md explains the scores and evidence. Browser output PDFs in tests/ are QA verification artifacts, **not** required for the hiring committee.

All figures, donors, funds, reports, consent states, photos and planning assumptions in the sample are illustrative. The photos are photorealistic concept art, not actual Harvard property or approved design. No messages were sent, records saved to Harvard systems, funding committed or site published.
