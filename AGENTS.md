# Project Conventions — ondralinek.cz

## Visual & UI System
- Follow the **Precision Engineering Spec Sheet** design system defined in `spec.css`: warm alabaster canvas (`#F4F5F3`), `1px solid #C8CCC7` structural grid hairlines, charcoal ink (`#14171A`), restrained cobalt accent (`#25548A`), and crisp grotesque + monospace typography.
- Never introduce gradients, drop shadows, glassmorphism, neon colors, or generic SaaS marketing layouts.
- Keep the page predominantly light-mode; reserve dark slate (`#16181A`) strictly for the collapsible `<output>` drawer of the inline command bar.
- Maintain a serious, senior backend/security engineering tone with subtle, understated dry wit in technical metadata.

## Engineering Constraints
- Zero external CSS/JS frameworks, CDNs, or third-party analytics/tracking scripts.
- All interactive enhancements (such as the inline `/` command bar) must degrade gracefully when JavaScript is disabled.
- Render dynamic text into the DOM using `textContent` rather than `innerHTML`.
