---
title: Changelog: what is new on the site
description: What changed on the EDLC site: new pages, updated facts and moved addresses, newest first. Pills across the site mark what the latest update added or changed.
---

# Changelog

The site keeps changing as we measure more and our tools move on. This page lists each update, newest first. Across the site, {{ new(updates[0].date | string) }} marks what the latest update added and {{ updated(updates[0].date | string) }} marks what it changed, until the next update.

{% for update in updates %}
## {{ update.date.strftime("%B") }} {{ update.date.day }}, {{ update.date.year }}

{% call table("Kind", "What changed") %}
{{ update.changes | join("\n") }}
{% endcall %}

{% endfor %}
{% call sources() %}
EDLC: `src/changes.toml`, and the [git history](https://github.com/miri-whl/edlc/commits/main) for the updates before December 30, 2026
{% endcall %}
